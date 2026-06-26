"""
ANÁLISIS CON PYSPARK PARA EL SISTEMA DE RECLUTAMIENTO
─────────────────────────────────────────────────────────────────────
Integra los códigos de la carpeta Codigos/ml_algorithms adaptados al
dominio de reclutamiento, usando PySpark MLlib.

Algoritmos implementados (3):
  1. PREDICCIÓN     → Regresión Lineal   (03_regresion_analytics.py)
  2. CLASIFICACIÓN  → Árbol de Decisión  (04_arboldedecision.py)
  3. SEGMENTACIÓN   → K-Means Clustering (02_kmeans.py)

Pipeline (igual que en la clase):
  • Carga de datos desde Django (candidatos reales)
  • Limpieza de datos (dropna, casting de tipos, manejo de nulos)
  • Validaciones de campo (rangos válidos, descarte de filas inválidas)
  • Feature Engineering con VectorAssembler
  • Entrenamiento / Predicción
  • Evaluación con métricas
─────────────────────────────────────────────────────────────────────
"""

import os
import sys
import atexit
import logging
import threading
import time

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.candidates.models import Candidate, CandidateProfile
from apps.ai_services.models import CandidateProfileMatching
from apps.evaluations.models import CandidateEvaluation

logger = logging.getLogger(__name__)


def _apply_pyspark_zope_patch():
    """
    Parche para el conflicto entre PySpark ML y zope.interface.

    PySpark's Params._copy_params hace getattr(cls, x) para cada x en dir(cls).
    El descriptor __provides__ de zope.interface lanza AttributeError en clases
    que no tienen la interfaz registrada, rompiendo la inicialización de cualquier
    clase ML (VectorAssembler, LinearRegression, etc.).

    Este parche reemplaza _copy_params con una versión que ignora AttributeError
    al hacer getattr, preservando el comportamiento original (incluido el
    _copy_new_parent que asigna el uid de la instancia al param).
    """
    try:
        import pyspark.ml.param as _ml_param

        if getattr(_ml_param.Params._copy_params, '_zope_patched', False):
            return  # Ya aplicado

        def _safe_copy_params(self):
            cls = type(self)
            src_params = []
            for x in dir(cls):
                try:
                    attr = getattr(cls, x)
                except AttributeError:
                    continue
                if isinstance(attr, _ml_param.Param):
                    src_params.append((x, attr))
            for name, param in src_params:
                setattr(self, name, param._copy_new_parent(self))

        _safe_copy_params._zope_patched = True
        _ml_param.Params._copy_params = _safe_copy_params
        logger.debug("Parche zope/PySpark aplicado correctamente.")
    except Exception as patch_exc:
        logger.warning("No se pudo aplicar el parche zope/PySpark: %s", patch_exc)


_apply_pyspark_zope_patch()


# ════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN DE LA SESIÓN SPARK
#   Equivalente a config/mongo_spark_conexion_sinnulos.py
#   pero adaptado para el sistema Django de reclutamiento.
# ════════════════════════════════════════════════════════════════════

_spark_session = None
_spark_lock = threading.Lock()
_spark_warmup_started = False


def get_or_create_spark():
    """
    Devuelve una sesión Spark singleton (una sola por proceso Django).
    Si Java/Spark no están disponibles, devuelve None.
    """
    global _spark_session
    if _spark_session is not None:
        return _spark_session

    with _spark_lock:
        if _spark_session is not None:
            return _spark_session

        start = time.perf_counter()

        try:
            # Configurar Python ejecutable para evitar problemas en Windows
            os.environ.setdefault('PYSPARK_PYTHON', sys.executable)
            os.environ.setdefault('PYSPARK_DRIVER_PYTHON', sys.executable)

            from pyspark.sql import SparkSession

            _spark_session = (
                SparkSession.builder
                .appName("ReclutamientoMLAnalytics")
                .master("local[*]")
                .config("spark.driver.memory", "1g")
                .config("spark.ui.enabled", "false")
                .config("spark.sql.shuffle.partitions", "4")
                .getOrCreate()
            )
            _spark_session.sparkContext.setLogLevel("ERROR")

            # Asegurar cierre al terminar el proceso
            atexit.register(_shutdown_spark)
            logger.info(
                "Spark listo para analytics en %.2fs",
                time.perf_counter() - start,
            )
            return _spark_session
        except Exception as exc:  # pragma: no cover
            logger.warning("No se pudo iniciar Spark: %s", exc)
            return None


def _start_spark_warmup():
    """
    Inicia Spark en segundo plano para que el primer request no pague
    todo el costo de arranque.
    """
    global _spark_warmup_started

    if _spark_warmup_started:
        return

    if os.name == 'nt':
        logger.info("Warmup de Spark omitido en Windows; analytics usan fallback local.")
        return

    _spark_warmup_started = True

    def _warmup_runner():
        try:
            logger.info("Iniciando warmup de Spark en segundo plano...")
            get_or_create_spark()
        except Exception:  # pragma: no cover
            logger.exception("Falló el warmup de Spark")

    threading.Thread(
        target=_warmup_runner,
        name='spark-warmup',
        daemon=True,
    ).start()


def _shutdown_spark():
    global _spark_session
    if _spark_session is not None:
        try:
            _spark_session.stop()
        except Exception:
            pass
        _spark_session = None


# ════════════════════════════════════════════════════════════════════
# LIMPIEZA Y VALIDACIONES — equivalente al pipeline de la clase
# ════════════════════════════════════════════════════════════════════

EDUCATION_LEVELS = {
    'none': 0, 'high_school': 1, 'preparatoria': 1,
    'technical': 2, 'tecnico': 2,
    'bachelor': 3, 'licenciatura': 3, 'university': 3,
    'master': 4, 'maestria': 4,
    'doctorate': 5, 'doctorado': 5, 'phd': 5,
}

POSITIVE_STATUSES = {
    'qualified', 'interview', 'offer', 'hired', 'offered',
    'interviewed', 'shortlisted', 'interview_scheduled',
}

FEATURE_COLS = [
    'years_experience',
    'education_level',
    'skills_count',
    'salary_expectation',
    'eval_avg_score',
    'technical_score',
    'experience_score',
]


def _encode_education(level: str) -> int:
    """Convierte el nivel educativo (texto) a número (0–5)."""
    if not level:
        return 0
    return EDUCATION_LEVELS.get(str(level).lower().strip(), 1)


def _safe_float(val, default=0.0):
    """Convierte a float con valor por defecto si falla."""
    try:
        if val is None:
            return default
        return float(val)
    except (TypeError, ValueError):
        return default


def _validate_row(row: dict) -> bool:
    """
    Validaciones de campo (rangos válidos para reclutamiento):
      • Años de experiencia 0–60
      • Nivel educativo 0–5
      • Skills 0–100
      • Salario 0–500 (en miles)
      • Evaluaciones 0–100
      • Match 0–100
    """
    if not (0 <= row['years_experience'] <= 60):
        return False
    if not (0 <= row['education_level'] <= 5):
        return False
    if not (0 <= row['skills_count'] <= 100):
        return False
    if not (0 <= row['salary_expectation'] <= 500):
        return False
    if not (0 <= row['eval_avg_score'] <= 100):
        return False
    if not (0 <= row['technical_score'] <= 100):
        return False
    if not (0 <= row['experience_score'] <= 100):
        return False
    if not (0 <= row['match_percentage'] <= 100):
        return False
    return True


def _build_rows():
    """
    Construye la lista de filas desde Django ORM con limpieza inicial.
    Equivalente al paso 'carga + limpieza' de la clase.
    """
    apps = CandidateProfile.objects.select_related('candidate', 'profile')
    rows = []

    for app in apps:
        c = app.candidate
        p = app.profile

        # ── Habilidades ──
        skills_count = 0
        if isinstance(c.skills, list):
            skills_count = len(c.skills)
        elif isinstance(c.skills, str) and c.skills:
            skills_count = len([s for s in c.skills.split(',') if s.strip()])

        # ── Promedio de evaluaciones ──
        evals = CandidateEvaluation.objects.filter(
            candidate=c, final_score__isnull=False
        )
        avg_score = 0.0
        if evals.exists():
            scores = [_safe_float(e.final_score) for e in evals]
            avg_score = sum(scores) / len(scores) if scores else 0.0

        # ── Scores del matching ──
        matchings = CandidateProfileMatching.objects.filter(
            candidate=c, profile=p
        ).first()
        tech_score = _safe_float(matchings.technical_skills_score) if matchings else 0.0
        exp_score = _safe_float(matchings.experience_score) if matchings else 0.0

        # ── Salario esperado (promedio en miles) ──
        sal_min = _safe_float(c.salary_expectation_min)
        sal_max = _safe_float(c.salary_expectation_max)
        if sal_min and sal_max:
            salary_mid = (sal_min + sal_max) / 2
        else:
            salary_mid = sal_min or sal_max
        salary_mid = salary_mid / 1000  # escala a miles

        row = {
            'years_experience': _safe_float(c.years_of_experience),
            'education_level': _encode_education(c.education_level),
            'skills_count': skills_count,
            'salary_expectation': salary_mid,
            'eval_avg_score': avg_score,
            'technical_score': tech_score,
            'experience_score': exp_score,
            'match_percentage': _safe_float(app.match_percentage),
            'label': 1 if app.status in POSITIVE_STATUSES else 0,
            'candidate_name': f'{c.first_name} {c.last_name}'.strip() or 'Sin nombre',
            'status': app.status or 'pending',
        }

        # ── Validación final ──
        if _validate_row(row):
            rows.append(row)

    return rows


_start_spark_warmup()


def _build_spark_dataframe(spark, rows):
    """
    Convierte filas a Spark DataFrame y arma el VectorAssembler.
    Equivalente al final de mongo_spark_conexion_sinnulos.py.
    """
    from pyspark.sql.types import (
        StructType, StructField, DoubleType, IntegerType, StringType
    )
    from pyspark.ml.feature import VectorAssembler
    from pyspark.sql.functions import col

    schema = StructType([
        StructField('years_experience', DoubleType(), True),
        StructField('education_level', DoubleType(), True),
        StructField('skills_count', DoubleType(), True),
        StructField('salary_expectation', DoubleType(), True),
        StructField('eval_avg_score', DoubleType(), True),
        StructField('technical_score', DoubleType(), True),
        StructField('experience_score', DoubleType(), True),
        StructField('match_percentage', DoubleType(), True),
        StructField('label', IntegerType(), True),
        StructField('candidate_name', StringType(), True),
        StructField('status', StringType(), True),
    ])

    spark_rows = [
        (
            float(r['years_experience']),
            float(r['education_level']),
            float(r['skills_count']),
            float(r['salary_expectation']),
            float(r['eval_avg_score']),
            float(r['technical_score']),
            float(r['experience_score']),
            float(r['match_percentage']),
            int(r['label']),
            r['candidate_name'],
            r['status'],
        )
        for r in rows
    ]

    df = spark.createDataFrame(spark_rows, schema=schema)

    # Limpieza extra (paso 4-5 de la clase)
    df = df.dropna(subset=FEATURE_COLS + ['match_percentage'])

    # Feature engineering — VectorAssembler (paso 7 de la clase)
    assembler = VectorAssembler(
        inputCols=FEATURE_COLS,
        outputCol='features',
        handleInvalid='skip',  # clave para evitar crash, igual que la clase
    )
    df_vector = assembler.transform(df)

    return df, df_vector


def _build_segmentation_fallback(rows, k, error_message=None):
    """
    Fallback local para K-Means cuando PySpark falla en entornos Windows.
    Conserva la misma forma de respuesta para no romper el frontend.
    """
    from sklearn.cluster import KMeans as SklearnKMeans
    from sklearn.metrics import silhouette_score
    from sklearn.preprocessing import StandardScaler

    feature_matrix = [
        [float(row[col]) for col in FEATURE_COLS]
        for row in rows
    ]

    scaler = StandardScaler()
    scaled_matrix = scaler.fit_transform(feature_matrix)

    model = SklearnKMeans(n_clusters=k, random_state=42, n_init=10)
    labels = model.fit_predict(scaled_matrix)
    silhouette = float(silhouette_score(scaled_matrix, labels)) if k < len(rows) else 0.0

    if silhouette > 0.5:
        quality = 'Excelente separación'
    elif silhouette > 0.2:
        quality = 'Aceptable'
    else:
        quality = 'Débil — clusters poco diferenciados'

    grouped_rows = {cluster_id: [] for cluster_id in range(k)}
    for row, label in zip(rows, labels):
        grouped_rows[int(label)].append(row)

    cluster_colors = [
        '#10b981', '#3b82f6', '#8b5cf6',
        '#f59e0b', '#ef4444', '#ec4899',
    ]

    raw_clusters = []
    for cluster_id in range(k):
        cluster_rows = grouped_rows.get(cluster_id, [])
        count = len(cluster_rows)

        avg_years = sum(float(r['years_experience']) for r in cluster_rows) / count
        avg_education = sum(float(r['education_level']) for r in cluster_rows) / count
        avg_skills = sum(float(r['skills_count']) for r in cluster_rows) / count
        avg_salary = sum(float(r['salary_expectation']) for r in cluster_rows) / count
        avg_eval = sum(float(r['eval_avg_score']) for r in cluster_rows) / count
        avg_match = sum(float(r['match_percentage']) for r in cluster_rows) / count

        raw_clusters.append({
            'cluster_id': cluster_id,
            'count': count,
            'avg_years_experience': round(avg_years, 1),
            'avg_education_level': round(avg_education, 2),
            'avg_skills_count': round(avg_skills, 1),
            'avg_salary_expectation': round(avg_salary, 1),
            'avg_eval_score': round(avg_eval, 1),
            'avg_match_percentage': round(avg_match, 1),
        })

    max_match = max((cluster['avg_match_percentage'] for cluster in raw_clusters), default=0)
    max_exp = max((cluster['avg_years_experience'] for cluster in raw_clusters), default=0)

    clusters = []
    for cluster in raw_clusters:
        if cluster['avg_match_percentage'] == max_match:
            label = 'Talento Estratégico'
            recommendation = 'Pool prioritario — alto match'
        elif cluster['avg_years_experience'] == max_exp:
            label = 'Senior Experto'
            recommendation = 'Pool especializado — mayor experiencia'
        else:
            label = 'Talento Operativo'
            recommendation = 'Pool en desarrollo — buen potencial'

        clusters.append({
            **cluster,
            'label': label,
            'color': cluster_colors[cluster['cluster_id'] % len(cluster_colors)],
            'recommendation': recommendation,
        })

    cluster_labels_map = {cluster['cluster_id']: cluster['label'] for cluster in clusters}
    assignments = []
    for row, label in zip(rows[:50], labels[:50]):
        assignments.append({
            'candidate': row['candidate_name'],
            'cluster': int(label),
            'cluster_label': cluster_labels_map.get(int(label), 'Sin etiqueta'),
            'match_percentage': round(float(row['match_percentage']), 1),
            'years_experience': float(row['years_experience']),
            'skills_count': float(row['skills_count']),
            'status': row['status'],
        })

    payload = {
        'algorithm': 'K-Means Clustering (fallback local)',
        'total_records': len(rows),
        'n_clusters': k,
        'silhouette_score': round(silhouette, 4),
        'quality': quality,
        'clusters': clusters,
        'assignments': assignments,
        'used_pyspark': False,
        'fallback_used': True,
    }

    if error_message:
        payload['fallback_reason'] = error_message

    return payload


def _build_prediction_fallback(rows, error_message=None):
    """Fallback local de regresión para entornos donde PySpark no es práctico."""
    import numpy as np
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
    from sklearn.model_selection import train_test_split

    feature_matrix = [[float(row[col]) for col in FEATURE_COLS] for row in rows]
    targets = [float(row['match_percentage']) for row in rows]

    X_train, X_test, y_train, y_test = train_test_split(
        feature_matrix,
        targets,
        test_size=0.2,
        random_state=42,
    )

    model = LinearRegression()
    model.fit(X_train, y_train)
    y_pred_test = model.predict(X_test)
    full_predictions = model.predict(feature_matrix)

    payload = {
        'algorithm': 'Regresión Lineal (fallback local)',
        'total_records': len(rows),
        'train_size': len(X_train),
        'test_size': len(X_test),
        'feature_names': FEATURE_COLS,
        'metrics': {
            'r2': round(float(r2_score(y_test, y_pred_test)), 4),
            'rmse': round(float(np.sqrt(mean_squared_error(y_test, y_pred_test))), 4),
            'mae': round(float(mean_absolute_error(y_test, y_pred_test)), 4),
            'intercept': round(float(model.intercept_), 4),
        },
        'coefficients': {
            name: round(float(model.coef_[index]), 4)
            for index, name in enumerate(FEATURE_COLS)
        },
        'predictions': [
            {
                'candidate': row['candidate_name'],
                'real': round(float(row['match_percentage']), 1),
                'predicted': round(float(predicted), 1),
                'years_experience': float(row['years_experience']),
                'education_level': float(row['education_level']),
            }
            for row, predicted in zip(rows[:50], full_predictions[:50])
        ],
        'used_pyspark': False,
        'fallback_used': True,
    }

    if error_message:
        payload['fallback_reason'] = error_message

    return payload


def _build_classification_fallback(rows, error_message=None):
    """Fallback local de árbol de decisión para entornos donde PySpark no es práctico."""
    from sklearn.metrics import accuracy_score, confusion_matrix
    from sklearn.model_selection import train_test_split
    from sklearn.tree import DecisionTreeClassifier, export_text

    feature_matrix = [[float(row[col]) for col in FEATURE_COLS] for row in rows]
    labels = [int(row['label']) for row in rows]

    X_train, X_test, y_train, y_test = train_test_split(
        feature_matrix,
        labels,
        test_size=0.2,
        random_state=42,
    )

    model = DecisionTreeClassifier(max_depth=4, random_state=42)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    full_predictions = model.predict(feature_matrix)
    cm = confusion_matrix(y_test, y_pred, labels=[0, 1])

    payload = {
        'algorithm': 'Árbol de Decisión (fallback local)',
        'total_records': len(rows),
        'train_size': len(X_train),
        'test_size': len(X_test),
        'feature_names': FEATURE_COLS,
        'accuracy': round(float(accuracy_score(y_test, y_pred)), 4),
        'confusion_matrix': {
            'true_negative': int(cm[0][0]) if cm.shape[0] > 0 else 0,
            'false_positive': int(cm[0][1]) if cm.shape[0] > 0 and cm.shape[1] > 1 else 0,
            'false_negative': int(cm[1][0]) if cm.shape[0] > 1 else 0,
            'true_positive': int(cm[1][1]) if cm.shape[0] > 1 and cm.shape[1] > 1 else 0,
        },
        'feature_importances': dict(
            sorted(
                {
                    name: round(float(model.feature_importances_[index]), 4)
                    for index, name in enumerate(FEATURE_COLS)
                }.items(),
                key=lambda item: item[1],
                reverse=True,
            )
        ),
        'tree_rules': '\n'.join(export_text(model, feature_names=FEATURE_COLS).split('\n')[:25]),
        'class_distribution': {
            'recommended': sum(1 for value in labels if value == 1),
            'not_recommended': sum(1 for value in labels if value == 0),
        },
        'max_depth': 4,
        'predictions': [
            {
                'candidate': row['candidate_name'],
                'status': row['status'],
                'real_label': int(row['label']),
                'predicted_label': int(predicted),
                'real_class': 'Recomendado' if int(row['label']) == 1 else 'No Recomendado',
                'predicted_class': 'Recomendado' if int(predicted) == 1 else 'No Recomendado',
                'match_percentage': round(float(row['match_percentage']), 1),
            }
            for row, predicted in zip(rows[:50], full_predictions[:50])
        ],
        'used_pyspark': False,
        'fallback_used': True,
    }

    if error_message:
        payload['fallback_reason'] = error_message

    return payload


# ════════════════════════════════════════════════════════════════════
# 1) PREDICCIÓN — REGRESIÓN LINEAL CON PYSPARK
#    Adaptado de: Codigos/ml_algorithms/03_regresion_analytics.py
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def spark_prediction_analysis(request):
    """
    PREDICCIÓN del % de compatibilidad de un candidato con el puesto.

    Usa Regresión Lineal de PySpark MLlib (pyspark.ml.regression).
    El sistema aprende de los candidatos anteriores para predecir,
    a partir de sus datos (experiencia, educación, habilidades, etc.),
    qué tan compatible es un nuevo candidato con el puesto.
    """
    rows = _build_rows()

    if len(rows) < 4:
        return Response({
            'error': 'Se necesitan al menos 4 candidatos válidos para entrenar.',
            'records_found': len(rows),
        }, status=200)

    if os.name == 'nt':
        logger.info(
            "spark_prediction_analysis: usando fallback local en Windows para evitar latencia extrema de PySpark"
        )
        return Response(
            _build_prediction_fallback(
                rows,
                'PySpark prediction tarda demasiado en Windows; usando fallback local.',
            ),
            status=200,
        )

    spark = get_or_create_spark()
    if spark is None:
        return Response({
            'error': 'No se pudo iniciar Spark. Verifica que Java esté instalado.',
        }, status=200)

    try:
        from pyspark.ml.regression import LinearRegression
        from pyspark.ml.evaluation import RegressionEvaluator

        df, df_vector = _build_spark_dataframe(spark, rows)
        total = df_vector.count()

        if total < 4:
            return Response({
                'error': 'Datos insuficientes después de la limpieza.',
                'records_found': total,
            }, status=200)

        # División 80/20 (igual que en clase)
        train, test = df_vector.randomSplit([0.8, 0.2], seed=42)

        # Regresión Lineal con PySpark
        lr = LinearRegression(
            featuresCol='features',
            labelCol='match_percentage',
            maxIter=50,
            regParam=0.0,
        )
        model = lr.fit(train)
        predictions = model.transform(test)

        # Evaluación con R² (igual que en clase)
        evaluator_r2 = RegressionEvaluator(
            labelCol='match_percentage',
            predictionCol='prediction',
            metricName='r2',
        )
        evaluator_rmse = RegressionEvaluator(
            labelCol='match_percentage',
            predictionCol='prediction',
            metricName='rmse',
        )
        evaluator_mae = RegressionEvaluator(
            labelCol='match_percentage',
            predictionCol='prediction',
            metricName='mae',
        )

        r2 = float(evaluator_r2.evaluate(predictions))
        rmse = float(evaluator_rmse.evaluate(predictions))
        mae = float(evaluator_mae.evaluate(predictions))

        # Coeficientes — qué variable influye más
        coefs = {}
        for i, name in enumerate(FEATURE_COLS):
            coefs[name] = round(float(model.coefficients[i]), 4)

        # Predicciones (sobre todo el dataset para visualización)
        full_pred = model.transform(df_vector)
        scatter = (
            full_pred.select(
                'candidate_name', 'match_percentage', 'prediction',
                'years_experience', 'education_level',
            )
            .limit(50)
            .collect()
        )
        predictions_list = [
            {
                'candidate': r['candidate_name'],
                'real': round(float(r['match_percentage']), 1),
                'predicted': round(float(r['prediction']), 1),
                'years_experience': float(r['years_experience']),
                'education_level': float(r['education_level']),
            }
            for r in scatter
        ]

        train_count = train.count()
        test_count = test.count()

        return Response({
            'algorithm': 'Regresión Lineal (PySpark MLlib)',
            'total_records': total,
            'train_size': train_count,
            'test_size': test_count,
            'feature_names': FEATURE_COLS,
            'metrics': {
                'r2': round(r2, 4),
                'rmse': round(rmse, 4),
                'mae': round(mae, 4),
                'intercept': round(float(model.intercept), 4),
            },
            'coefficients': coefs,
            'predictions': predictions_list,
            'used_pyspark': True,
        })
    except Exception as exc:
        logger.exception("Error en spark_prediction_analysis")
        try:
            return Response(_build_prediction_fallback(rows, str(exc)), status=200)
        except Exception:
            return Response({
                'error': f'Error ejecutando el análisis: {exc}',
            }, status=200)


# ════════════════════════════════════════════════════════════════════
# 2) CLASIFICACIÓN — ÁRBOL DE DECISIÓN CON PYSPARK
#    Adaptado de: Codigos/ml_algorithms/04_arboldedecision.py
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def spark_classification_analysis(request):
    """
    CLASIFICACIÓN del candidato: Recomendado vs No Recomendado.

    Usa el Árbol de Decisión de PySpark MLlib
    (pyspark.ml.classification.DecisionTreeClassifier).

    El sistema aprende reglas claras tipo:
       "si experiencia > 5 años Y match > 75% → Recomendado"
    a partir del historial de candidatos.
    """
    rows = _build_rows()

    if len(rows) < 4:
        return Response({
            'error': 'Se necesitan al menos 4 candidatos válidos para entrenar.',
            'records_found': len(rows),
        }, status=200)

    if os.name == 'nt':
        logger.info(
            "spark_classification_analysis: usando fallback local en Windows para evitar latencia extrema de PySpark"
        )
        return Response(
            _build_classification_fallback(
                rows,
                'PySpark classification tarda demasiado en Windows; usando fallback local.',
            ),
            status=200,
        )

    spark = get_or_create_spark()
    if spark is None:
        return Response({
            'error': 'No se pudo iniciar Spark. Verifica que Java esté instalado.',
        }, status=200)

    try:
        from pyspark.ml.classification import DecisionTreeClassifier
        from pyspark.ml.evaluation import MulticlassClassificationEvaluator

        df, df_vector = _build_spark_dataframe(spark, rows)
        total = df_vector.count()

        if total < 4:
            return Response({
                'error': 'Datos insuficientes después de la limpieza.',
                'records_found': total,
            }, status=200)

        # División 80/20
        train, test = df_vector.randomSplit([0.8, 0.2], seed=42)

        # Árbol de decisión (maxDepth=4, igual que la clase)
        dt = DecisionTreeClassifier(
            featuresCol='features',
            labelCol='label',
            maxDepth=4,
            seed=42,
        )
        model = dt.fit(train)
        predictions = model.transform(test)

        # Evaluación con accuracy (igual que la clase)
        evaluator = MulticlassClassificationEvaluator(
            labelCol='label',
            predictionCol='prediction',
            metricName='accuracy',
        )
        accuracy = float(evaluator.evaluate(predictions))

        # Matriz de confusión a partir de groupBy (al estilo PySpark)
        cm_rows = (
            predictions.groupBy('label', 'prediction')
            .count()
            .collect()
        )
        cm = {'tn': 0, 'fp': 0, 'fn': 0, 'tp': 0}
        for row in cm_rows:
            real = int(row['label'])
            pred = int(row['prediction'])
            count = int(row['count'])
            if real == 0 and pred == 0:
                cm['tn'] += count
            elif real == 0 and pred == 1:
                cm['fp'] += count
            elif real == 1 and pred == 0:
                cm['fn'] += count
            elif real == 1 and pred == 1:
                cm['tp'] += count

        # Importancia de variables (igual que la clase)
        importances = {}
        for i, name in enumerate(FEATURE_COLS):
            importances[name] = round(float(model.featureImportances[i]), 4)
        importances = dict(
            sorted(importances.items(), key=lambda x: x[1], reverse=True)
        )

        # Estructura del árbol (toDebugString — igual que la clase)
        tree_rules = str(model.toDebugString)
        # Limpiar texto (sólo primeras líneas para legibilidad)
        tree_rules_short = '\n'.join(tree_rules.split('\n')[:25])

        # Distribución de clases
        dist_rows = df_vector.groupBy('label').count().collect()
        dist = {'recommended': 0, 'not_recommended': 0}
        for r in dist_rows:
            if int(r['label']) == 1:
                dist['recommended'] = int(r['count'])
            else:
                dist['not_recommended'] = int(r['count'])

        # Predicciones por candidato (las primeras 50)
        full_pred = model.transform(df_vector)
        pred_rows = (
            full_pred.select(
                'candidate_name', 'status',
                'label', 'prediction',
                'match_percentage',
            )
            .limit(50)
            .collect()
        )
        predictions_list = [
            {
                'candidate': r['candidate_name'],
                'status': r['status'],
                'real_label': int(r['label']),
                'predicted_label': int(r['prediction']),
                'real_class': 'Recomendado' if int(r['label']) == 1 else 'No Recomendado',
                'predicted_class': 'Recomendado' if int(r['prediction']) == 1 else 'No Recomendado',
                'match_percentage': round(float(r['match_percentage']), 1),
            }
            for r in pred_rows
        ]

        train_count = train.count()
        test_count = test.count()

        return Response({
            'algorithm': 'Árbol de Decisión (PySpark MLlib)',
            'total_records': total,
            'train_size': train_count,
            'test_size': test_count,
            'feature_names': FEATURE_COLS,
            'accuracy': round(accuracy, 4),
            'confusion_matrix': {
                'true_negative': cm['tn'],
                'false_positive': cm['fp'],
                'false_negative': cm['fn'],
                'true_positive': cm['tp'],
            },
            'feature_importances': importances,
            'tree_rules': tree_rules_short,
            'class_distribution': dist,
            'max_depth': 4,
            'predictions': predictions_list,
            'used_pyspark': True,
        })
    except Exception as exc:
        logger.exception("Error en spark_classification_analysis")
        try:
            return Response(_build_classification_fallback(rows, str(exc)), status=200)
        except Exception:
            return Response({
                'error': f'Error ejecutando el análisis: {exc}',
            }, status=200)


# ════════════════════════════════════════════════════════════════════
# 3) SEGMENTACIÓN — KMEANS CLUSTERING CON PYSPARK
#    Adaptado de: Codigos/ml_algorithms/02_kmeans.py
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def spark_segmentation_analysis(request):
    """
    SEGMENTACIÓN del talento — agrupa candidatos similares.

    Usa K-Means de PySpark MLlib (pyspark.ml.clustering.KMeans).
    El sistema agrupa automáticamente a los candidatos en pools de
    talento similares (por ejemplo: Senior Estratégico, Intermedio,
    Junior Operativo), basándose en sus características.
    """
    try:
        k = int(request.GET.get('k', 3))
    except (TypeError, ValueError):
        k = 3
    k = max(2, min(k, 6))  # validar rango

    rows = _build_rows()

    if len(rows) < max(6, k * 2):
        return Response({
            'error': f'Se necesitan al menos {max(6, k * 2)} candidatos para {k} clusters.',
            'records_found': len(rows),
        }, status=200)

    if os.name == 'nt':
        logger.info(
            "spark_segmentation_analysis: usando fallback local en Windows para evitar crash de PySpark K-Means"
        )
        return Response(
            _build_segmentation_fallback(
                rows,
                k,
                'PySpark K-Means es inestable en Windows; usando fallback local.',
            ),
            status=200,
        )

    spark = get_or_create_spark()
    if spark is None:
        return Response({
            'error': 'No se pudo iniciar Spark. Verifica que Java esté instalado.',
        }, status=200)

    try:
        from pyspark.ml.clustering import KMeans
        from pyspark.ml.evaluation import ClusteringEvaluator
        from pyspark.sql.functions import avg as F_avg, count as F_count

        df, df_vector = _build_spark_dataframe(spark, rows)
        total = df_vector.count()

        if total < k * 2:
            return Response({
                'error': 'Datos insuficientes después de la limpieza.',
                'records_found': total,
            }, status=200)

        # KMeans con k clusters (igual que la clase)
        kmeans = KMeans(
            k=k,
            seed=42,
            featuresCol='features',
            predictionCol='cluster',
        )
        model = kmeans.fit(df_vector)
        result = model.transform(df_vector)

        # Evaluación: Silhouette Score (igual que la clase)
        evaluator = ClusteringEvaluator(
            featuresCol='features',
            predictionCol='cluster',
            metricName='silhouette',
        )
        silhouette = float(evaluator.evaluate(result))

        if silhouette > 0.5:
            quality = 'Excelente separación'
        elif silhouette > 0.2:
            quality = 'Aceptable'
        else:
            quality = 'Débil — clusters poco diferenciados'

        # Estadísticas por cluster
        cluster_stats = (
            result.groupBy('cluster')
            .agg(
                F_count('*').alias('count'),
                F_avg('years_experience').alias('avg_years'),
                F_avg('education_level').alias('avg_education'),
                F_avg('skills_count').alias('avg_skills'),
                F_avg('salary_expectation').alias('avg_salary'),
                F_avg('eval_avg_score').alias('avg_eval'),
                F_avg('match_percentage').alias('avg_match'),
            )
            .orderBy('cluster')
            .collect()
        )

        # Etiquetas automáticas (interpretación, como en la clase)
        max_match = max((float(r['avg_match']) for r in cluster_stats), default=0)
        max_exp = max((float(r['avg_years']) for r in cluster_stats), default=0)

        cluster_colors = [
            '#10b981', '#3b82f6', '#8b5cf6',
            '#f59e0b', '#ef4444', '#ec4899',
        ]
        clusters = []
        for row in cluster_stats:
            cid = int(row['cluster'])
            avg_match = round(float(row['avg_match']), 1)
            avg_exp = round(float(row['avg_years']), 1)

            if avg_match == max_match:
                label = 'Talento Estratégico'
                recommendation = 'Pool prioritario — alto match'
            elif avg_exp == max_exp:
                label = 'Senior Experto'
                recommendation = 'Pool especializado — mayor experiencia'
            else:
                label = 'Talento Operativo'
                recommendation = 'Pool en desarrollo — buen potencial'

            clusters.append({
                'cluster_id': cid,
                'count': int(row['count']),
                'label': label,
                'color': cluster_colors[cid % len(cluster_colors)],
                'recommendation': recommendation,
                'avg_years_experience': avg_exp,
                'avg_education_level': round(float(row['avg_education']), 2),
                'avg_skills_count': round(float(row['avg_skills']), 1),
                'avg_salary_expectation': round(float(row['avg_salary']), 1),
                'avg_eval_score': round(float(row['avg_eval']), 1),
                'avg_match_percentage': avg_match,
            })

        # Asignaciones por candidato (primeros 50)
        assign_rows = (
            result.select(
                'candidate_name', 'cluster',
                'match_percentage', 'years_experience', 'skills_count', 'status',
            )
            .limit(50)
            .collect()
        )
        cluster_labels_map = {c['cluster_id']: c['label'] for c in clusters}
        assignments = [
            {
                'candidate': r['candidate_name'],
                'cluster': int(r['cluster']),
                'cluster_label': cluster_labels_map.get(int(r['cluster']), 'Sin etiqueta'),
                'match_percentage': round(float(r['match_percentage']), 1),
                'years_experience': float(r['years_experience']),
                'skills_count': float(r['skills_count']),
                'status': r['status'],
            }
            for r in assign_rows
        ]

        return Response({
            'algorithm': 'K-Means Clustering (PySpark MLlib)',
            'total_records': total,
            'n_clusters': k,
            'silhouette_score': round(silhouette, 4),
            'quality': quality,
            'clusters': clusters,
            'assignments': assignments,
            'used_pyspark': True,
        })
    except Exception as exc:
        logger.exception("Error en spark_segmentation_analysis")
        try:
            fallback_payload = _build_segmentation_fallback(rows, k, str(exc))
            logger.warning(
                "spark_segmentation_analysis: usando fallback local por error de PySpark: %s",
                exc,
            )
            return Response(fallback_payload, status=200)
        except Exception:
            logger.exception("Error en fallback de segmentación")
            return Response({
                'error': f'Error ejecutando el análisis: {exc}',
            }, status=200)
