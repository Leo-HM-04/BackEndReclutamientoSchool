# Módulo Data Quality & KDD

Implementación productiva de calidad/limpieza de datos, importación
robusta y pipeline KDD para el sistema de reclutamiento.

## 1. Arquitectura

```
apps/data_quality/
├── models.py            ← ImportJob, CleaningScan, DataQualityIssue, KDDRun
├── apps.py              ← AppConfig con ObjectIdAutoField (django-mongodb-backend)
├── views.py             ← endpoints REST
├── serializers.py
├── urls.py              ← montado en /api/data-quality/
├── services/
│   ├── null_strategies.py   ← drop / keep_and_flag / impute_defaults
│   ├── validation.py        ← validate_candidate_row, is_valid_email, is_valid_phone
│   ├── cleaning.py          ← clean_text, normalize_email/phone, detect_mojibake
│   ├── quality_scan.py      ← scan_candidates_quality, scan_clients_quality
│   ├── import_service.py    ← preview_import_file, run_import_job (CSV + XLSX)
│   └── kdd_pipeline.py      ← run_kdd_pipeline (Selection→…→Evaluation)
├── management/commands/
│   ├── scan_quality.py      ← python manage.py scan_quality
│   └── seed_synthetic.py    ← python manage.py seed_synthetic --candidates 50
└── tests/
    ├── conftest.py          ← inicializa Django para los tests
    └── test_services.py     ← 27 tests unitarios (pasan sin DB)
```

Frontend:

```
FrontEnd_Reclutamiento/src/components/DataQualityDashboard.tsx
```

Integrado al sidebar del **director** y del **supervisor** como
"Calidad de Datos" (`fa-database`).

## 2. Endpoints

Base: `/api/data-quality/`

| Método | Ruta                       | Descripción                          | Permiso          |
|--------|----------------------------|--------------------------------------|------------------|
| GET    | `/dashboard/`              | Resumen para el frontend             | autenticado      |
| POST   | `/scans/candidates/`       | Lanza scan de candidatos             | director/admin   |
| POST   | `/scans/clients/`          | Lanza scan de clientes               | director/admin   |
| GET    | `/scans/`                  | Lista de scans                       | autenticado      |
| GET    | `/scans/<id>/`             | Detalle de un scan                   | autenticado      |
| GET    | `/scans/<id>/issues/`      | Issues del scan (filtros: severity, issue_type) | autenticado |
| POST   | `/imports/preview/`        | Sube archivo y muestra preview       | director/admin   |
| POST   | `/imports/run/`            | Ejecuta la importación               | director/admin   |
| GET    | `/imports/`                | Lista de import jobs                 | autenticado      |
| GET    | `/imports/<id>/`           | Detalle de un import job             | autenticado      |
| POST   | `/kdd/run/`                | Ejecuta el pipeline KDD              | director/admin   |
| GET    | `/kdd/`                    | Lista de KDD runs                    | autenticado      |
| GET    | `/kdd/<id>/`               | Detalle de un KDD run                | autenticado      |

## 3. Estrategias de nulos

Tres modos formales, configurables por proceso:

| Valor             | Comportamiento                                              |
|-------------------|-------------------------------------------------------------|
| `drop_nulls`      | Descarta filas con campos críticos nulos.                   |
| `keep_and_flag`   | Mantiene la fila y agrega `_null_fields` para reporte.      |
| `impute_defaults` | Sustituye por defaults seguros (string vacío por defecto).  |

Disponible en: `apps.data_quality.services.null_strategies.apply_null_strategy`.

## 4. Importación robusta CSV / XLSX

Mejora sustancial sobre `bulk_upload` original:

- **Soporta CSV y XLSX** (XLSX vía `openpyxl`, ya en `requirements.txt`).
- **Preview** con detección automática de columnas + mapping sugerido
  (heurística sobre nombres comunes en ES/EN).
- **Mapping explícito** desde el frontend antes de importar.
- **Validación por fila** vía `validate_candidate_row` (campos
  requeridos, email, teléfono, rangos).
- **Estrategia de nulos** configurable.
- **Política de duplicados** por email: `skip` o `update`.
- **Auditoría completa**: `ImportJob` persiste contadores, errores y
  metadata. Las filas problemáticas quedan también como
  `DataQualityIssue` vinculados al job.

### Ejemplo de uso (frontend → backend)

```http
POST /api/data-quality/imports/preview/
Content-Type: multipart/form-data
Authorization: Bearer <token>

file=<archivo.csv>
```

Respuesta:

```json
{
  "headers": ["Nombre", "Apellido", "Email", "..."],
  "suggested_mapping": {"Nombre": "first_name", "Email": "email", ...},
  "available_target_fields": ["first_name", "last_name", "email", "phone", ...],
  "sample_rows": [...],
  "total_rows": 245,
  "xlsx_supported": true
}
```

```http
POST /api/data-quality/imports/run/
Content-Type: multipart/form-data

file=<archivo.csv>
column_mapping={"Nombre":"first_name","Email":"email"}
null_strategy=keep_and_flag
dedupe_policy=skip
```

## 5. Escaneo de calidad

`scan_candidates_quality` y `scan_clients_quality` analizan toda la
colección (o un `limit` para debug) y detectan:

- **Campos críticos vacíos** (severity `critical`).
- **Emails inválidos** (`error`).
- **Teléfonos sospechosos** — menos de 7 dígitos (`warning`).
- **Mojibake** — UTF-8 mal decodificado tipo `TÃ©cnico` (`warning`).
  Generaliza la idea detrás de `fix_encoding.py` (que sigue siendo el
  parche puntual para datos ya corruptos).
- **Duplicados exactos** por email (`error`).
- **Duplicados probables** por nombre normalizado (`info`).

Cada problema se persiste como `DataQualityIssue`, asociado al
`CleaningScan` correspondiente. El scan reporta `completeness_pct`
global y conteos por severidad/tipo.

## 6. Pipeline KDD explícito

`run_kdd_pipeline` ejecuta y persiste las 5 fases canónicas:

1. **Selection** — selecciona aplicaciones de candidatos con features
   completos.
2. **Cleaning** — aplica la estrategia de nulos elegida.
3. **Transformation** — cast a float y relleno con cero por defecto.
4. **Data Mining** — algoritmo configurable:
   - `quality_only` (sin algoritmo, sólo audita la calidad)
   - `regression` (sklearn LinearRegression)
   - `decision_tree` (DecisionTreeClassifier)
   - `kmeans` (con `k` parametrizable)
5. **Evaluation** — métrica + grado (`Excelente`, `Bueno`, …).

Cada paso reporta su duración. El resumen global queda en
`KDDRun.summary`; los pasos detallados en `KDDRun.step_results`.

> Nota arquitectónica: el mining se ejecuta con **sklearn** (no
> PySpark) para que el pipeline KDD sea 100% portable en Windows sin
> depender del warmup de Spark. Para los análisis con PySpark MLlib,
> ver `apps/ai_services/ml_analytics_spark.py`. Ambos coexisten y no
> se duplican: el pipeline KDD es la vista *proceso* (auditable, paso
> a paso), Spark es la vista *algoritmo distribuido* del mismo
> dataset.

## 7. Management commands

```bash
# Escaneo global
python manage.py scan_quality
python manage.py scan_quality --entity candidate
python manage.py scan_quality --entity client --limit 100
python manage.py scan_quality --no-persist           # dry run

# Generación de candidatos sintéticos (demo / local)
python manage.py seed_synthetic --candidates 50
python manage.py seed_synthetic --candidates 10 --dry-run
python manage.py seed_synthetic --clear-existing --candidates 100
```

`seed_synthetic` **no reemplaza** `seed_data.py` — ese sigue siendo
útil para escenarios end-to-end con perfiles, clientes y evaluaciones
poblados. `seed_synthetic` es la vía rápida para poblar **candidatos
puros** en demo.

## 8. Frontend

`/director` y `/supervisor` ahora tienen una sección **Calidad de
Datos** con tres pestañas:

- **Calidad** — métricas globales, último scan por entidad, breakdowns
  por severidad y por tipo de issue.
- **Importación** — subida de archivo, preview con mapping editable,
  selectores de estrategia de nulos / duplicados, ejecutor.
- **Pipeline KDD** — ejecuta corridas (algoritmo + nulos + parámetros),
  lista las últimas con sus pasos.

## 9. Tests

`apps/data_quality/tests/test_services.py` cubre lógica pura sin DB:

- 11 tests de `cleaning` (trim, mojibake, normalize, safe cast)
- 8 tests de `validation` (email, phone, validate_candidate_row)
- 4 tests de `null_strategies` (drop/keep/impute, string→enum)
- 4 tests de `import_service` (auto-mapping, preview CSV, BOM, formato inválido)

Total: **27/27 pasando**.

```bash
python -m pytest apps/data_quality/tests/test_services.py -p no:django -q
```

## 10. MongoDB-Spark (estado actual)

PySpark está integrado en `apps/ai_services/ml_analytics_spark.py`
con:

- Sesión Spark singleton, lazy.
- Parche `_apply_pyspark_zope_patch` documentado en el código para el
  conflicto conocido entre `zope.interface` y `pyspark.ml.param`.
- Fallback local en Windows (`_start_spark_warmup` omite Spark en
  `os.name == 'nt'`).

**El conector oficial MongoDB-Spark NO está integrado de forma
productiva** porque:

- La conexión actual a MongoDB usa `django-mongodb-backend` (no requiere
  JVM ni JARs).
- Inyectar el conector oficial agrega dependencia frágil (descarga de
  JARs en runtime, problemas en Windows).
- Para el volumen actual el dataset cabe en memoria local; el conector
  no aporta ganancia real.

**Recomendación**: dejar Spark integrado como motor de algoritmos
(MLlib) sobre datos servidos por Django, y reservar el conector
MongoDB-Spark para un eventual escenario de Big Data real. La
arquitectura actual cumple con el objetivo pedagógico (PySpark MLlib
real) sin frágilidad operativa.

## 11. Riesgos y pendientes reales

- **No-mapping completo de duplicados probables**: la heurística es
  por nombre normalizado. Para fuzzy matching real (Levenshtein,
  Jaro-Winkler) se requiere otra iteración.
- **XLSX requiere openpyxl** (ya en requirements). Si no está, el
  preview lo reporta (`xlsx_supported: false`) y permite seguir con
  CSV.
- **KDD mining usa sklearn** intencionalmente; quien quiera mining con
  Spark debe usar los endpoints `/analytics/spark/...` existentes.
- **Tests con DB**: los integration tests contra MongoDB no se
  incluyen aquí porque el repo no tiene runner pytest-django
  preconfigurado. Los servicios *son* unit-testeables sin DB.
- **Permisos**: la separación director/admin se hace por `user.role`;
  si tu setup usa otra convención, ajusta `_is_director_or_admin` en
  `views.py`.
