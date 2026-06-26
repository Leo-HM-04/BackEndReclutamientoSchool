"""
Servicio ETL de `mercared_clientes.csv` (ejercicio Sección 3, pasos f-l).

Centraliza la lógica para que la consuman:
  • el comando de management  `mercared_etl`  (salida por consola), y
  • el endpoint REST  /api/data-quality/mercared-etl/  (dashboard del director).

Motor principal: PySpark. Si Spark/Java no está disponible (p. ej. Windows sin
configurar) cae automáticamente a un fallback equivalente con pandas, igual que el
resto de la analítica del proyecto (ver apps/ai_services/ml_analytics_spark.py).

`run_mercared_etl()` devuelve un dict serializable con todo lo que el dashboard
necesita y, además, persiste dos archivos en `data/`:
  • mercared_limpio.json        → dataset limpio (requisito literal del paso l)
  • mercared_etl_result.json    → resultado completo (meta + métricas) para el GET
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone

from django.conf import settings

# Columnas numéricas candidatas a imputación por mediana (paso h).
NUMERIC_COLS = ["num_compras", "promedio_ticket", "quejas"]

DEFAULT_INPUT = os.path.join(settings.BASE_DIR, "data", "mercared_clientes.csv")
DEFAULT_CLEAN_OUTPUT = os.path.join(settings.BASE_DIR, "data", "mercared_limpio.json")
RESULT_FILE = os.path.join(settings.BASE_DIR, "data", "mercared_etl_result.json")


# ════════════════════════════════════════════════════════════════════════════
# API pública
# ════════════════════════════════════════════════════════════════════════════

def run_mercared_etl(input_path=None, output_path=None, engine="auto"):
    """Ejecuta el ETL completo (pasos f-l) y devuelve el resultado como dict.

    engine: 'auto' (Spark con fallback), 'spark' (obliga Spark) o 'pandas'.
    Lanza FileNotFoundError si el CSV no existe, y RuntimeError si se pide
    'spark' explícitamente y no está disponible.
    """
    input_path = input_path or DEFAULT_INPUT
    output_path = output_path or DEFAULT_CLEAN_OUTPUT

    if not os.path.exists(input_path):
        raise FileNotFoundError(f"No se encontró el CSV: {input_path}")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    used_engine = "pandas"
    if engine in ("auto", "spark"):
        spark = _try_get_spark()
        if spark is not None:
            result = _run_spark(spark, input_path)
            used_engine = "spark"
        elif engine == "spark":
            raise RuntimeError("Se pidió engine='spark' pero PySpark/Java no está disponible.")
        else:
            result = _run_pandas(input_path)
    else:
        result = _run_pandas(input_path)

    result["engine"] = used_engine
    result["generated_at"] = datetime.now(timezone.utc).isoformat()
    result["input_file"] = os.path.basename(input_path)
    result["output_file"] = os.path.basename(output_path)

    # l) Guardar dataset limpio (requisito literal del ejercicio).
    _write_json(result["records"], output_path)
    # Resultado completo (meta + métricas) para que el GET del dashboard lo lea.
    _write_json(result, RESULT_FILE)

    return result


def load_last_result():
    """Devuelve el último resultado persistido o None si aún no se corrió el ETL."""
    if not os.path.exists(RESULT_FILE):
        return None
    try:
        with open(RESULT_FILE, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (json.JSONDecodeError, OSError):
        return None


# ════════════════════════════════════════════════════════════════════════════
# Motor 1: PySpark
# ════════════════════════════════════════════════════════════════════════════

def _try_get_spark():
    try:
        from apps.ai_services.ml_analytics_spark import get_or_create_spark
        return get_or_create_spark()
    except Exception:  # pragma: no cover - depende del entorno
        return None


def _run_spark(spark, input_path):
    from pyspark.sql import functions as F
    from pyspark.sql.types import DoubleType
    from pyspark.ml.feature import Imputer

    # f) Cargar el CSV en un DataFrame de Spark.
    df = spark.read.csv(input_path, header=True, inferSchema=True)

    # g) Esquema inferido + conteo de registros.
    schema = [{"name": f.name, "type": f.dataType.simpleString()} for f in df.schema.fields]
    total = df.count()

    # h) Imputar la mediana en columnas numéricas con NaN.
    for c in NUMERIC_COLS:
        df = df.withColumn(c, F.col(c).cast(DoubleType()))
    imputer = Imputer(strategy="median", inputCols=NUMERIC_COLS, outputCols=NUMERIC_COLS)
    model = imputer.fit(df)
    df = model.transform(df)
    medians = {k: round(float(v), 2) for k, v in model.surrogateDF.collect()[0].asDict().items()}

    # i) valor_cliente = num_compras * promedio_ticket.
    df = df.withColumn(
        "valor_cliente", F.round(F.col("num_compras") * F.col("promedio_ticket"), 2)
    )

    # j) Clientes con abandono = 1 y más de 5 quejas.
    en_riesgo_df = df.filter((F.col("abandono") == 1) & (F.col("quejas") > 5))
    en_riesgo = [r.asDict() for r in en_riesgo_df.collect()]

    # k) Métricas por estado.
    por_estado_df = (
        df.groupBy("estado")
        .agg(
            F.count("*").alias("total_clientes"),
            F.round(F.avg("promedio_ticket"), 2).alias("promedio_ticket"),
            F.round(F.avg("abandono"), 4).alias("tasa_abandono"),
        )
        .orderBy(F.col("tasa_abandono").desc())
    )
    por_estado = [r.asDict() for r in por_estado_df.collect()]

    records = [r.asDict() for r in df.collect()]
    return _assemble(schema, total, medians, records, en_riesgo, por_estado)


# ════════════════════════════════════════════════════════════════════════════
# Motor 2: pandas (fallback equivalente)
# ════════════════════════════════════════════════════════════════════════════

def _run_pandas(input_path):
    import pandas as pd

    # f) Cargar el CSV.
    df = pd.read_csv(input_path)

    # g) Esquema inferido + conteo.
    schema = [{"name": c, "type": str(t)} for c, t in df.dtypes.items()]
    total = int(len(df))

    # h) Imputar mediana en columnas numéricas con NaN.
    medians = {}
    for c in NUMERIC_COLS:
        df[c] = pd.to_numeric(df[c], errors="coerce")
        mediana = df[c].median()
        medians[c] = round(float(mediana), 2)
        df[c] = df[c].fillna(mediana)

    # i) valor_cliente = num_compras * promedio_ticket.
    df["valor_cliente"] = (df["num_compras"] * df["promedio_ticket"]).round(2)

    # j) abandono = 1 y quejas > 5.
    en_riesgo_df = df[(df["abandono"] == 1) & (df["quejas"] > 5)]
    en_riesgo = json.loads(en_riesgo_df.to_json(orient="records", force_ascii=False))

    # k) Métricas por estado.
    por_estado_df = (
        df.groupby("estado")
        .agg(
            total_clientes=("id_cliente", "count"),
            promedio_ticket=("promedio_ticket", "mean"),
            tasa_abandono=("abandono", "mean"),
        )
        .round({"promedio_ticket": 2, "tasa_abandono": 4})
        .sort_values("tasa_abandono", ascending=False)
        .reset_index()
    )
    por_estado = json.loads(por_estado_df.to_json(orient="records", force_ascii=False))

    records = json.loads(df.to_json(orient="records", force_ascii=False))
    return _assemble(schema, total, medians, records, en_riesgo, por_estado)


# ════════════════════════════════════════════════════════════════════════════
# Helpers
# ════════════════════════════════════════════════════════════════════════════

def _assemble(schema, total, medians, records, en_riesgo, por_estado):
    return {
        "schema": schema,
        "total_registros": total,
        "medians": medians,
        "records": records,
        "en_riesgo": en_riesgo,
        "en_riesgo_count": len(en_riesgo),
        "por_estado": por_estado,
    }


def _write_json(payload, path):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
