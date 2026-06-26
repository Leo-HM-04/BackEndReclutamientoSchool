"""
Pipeline KDD explícito y reutilizable.

KDD = Knowledge Discovery in Databases. 5 pasos formales:

  1. Selection      — qué subset de datos vamos a analizar
  2. Cleaning       — limpieza + manejo de nulos + outliers
  3. Transformation — feature engineering, encoding, escalado
  4. Data Mining    — algoritmo (regresión / árbol / kmeans)
  5. Evaluation     — métricas y presentación de resultados

Persistencia: cada corrida queda registrada en KDDRun con los
resultados intermedios por paso (step_results) y resumen global.

Reutiliza el módulo PySpark si está disponible (ml_analytics_spark.py);
de lo contrario, se apoya en sklearn (ml_analytics.py / ml_analytics_advanced.py)
para no romper Windows.
"""
from __future__ import annotations

import logging
import time
from typing import Any

from django.utils import timezone

from ..models import (
    ENTITY_CANDIDATE,
    JOB_STATUS_COMPLETED,
    JOB_STATUS_FAILED,
    JOB_STATUS_RUNNING,
    KDDRun,
    KDD_STEP_CLEANING,
    KDD_STEP_EVALUATION,
    KDD_STEP_MINING,
    KDD_STEP_SELECTION,
    KDD_STEP_TRANSFORMATION,
)
from .null_strategies import NullStrategy, apply_null_strategy

logger = logging.getLogger(__name__)


def _step(name: str, started: float, **extra) -> dict:
    return {
        'step': name,
        'duration_seconds': round(time.perf_counter() - started, 3),
        **extra,
    }


def _build_candidate_rows() -> list[dict]:
    """
    Selection: trae las aplicaciones de candidatos con sus features.
    Devuelve dicts (no DataFrames) para mantener este pipeline ligero
    e independiente de pandas/spark.
    """
    from apps.candidates.models import Candidate, CandidateProfile
    from apps.ai_services.models import CandidateProfileMatching
    from apps.evaluations.models import CandidateEvaluation

    EDU = {
        'none': 0, 'high_school': 1, 'preparatoria': 1,
        'technical': 2, 'tecnico': 2,
        'bachelor': 3, 'licenciatura': 3, 'university': 3,
        'master': 4, 'maestria': 4,
        'doctorate': 5, 'doctorado': 5, 'phd': 5,
    }

    def encode_edu(level):
        if not level:
            return 0
        return EDU.get(str(level).lower().strip(), 1)

    def to_float(value, default=0.0):
        try:
            return float(value) if value is not None else default
        except (TypeError, ValueError):
            return default

    # Pre-agregación para evitar N+1: en lugar de consultar evaluaciones y
    # matching por cada aplicación dentro del bucle, se cargan en dos pasadas
    # y se indexan en memoria.
    from collections import defaultdict

    eval_scores: dict[Any, list[float]] = defaultdict(list)
    for ev in CandidateEvaluation.objects.filter(
        final_score__isnull=False
    ).values('candidate', 'final_score'):
        eval_scores[ev['candidate']].append(to_float(ev['final_score']))

    match_index: dict[tuple, dict] = {}
    for m in CandidateProfileMatching.objects.all().values(
        'candidate', 'profile', 'technical_skills_score', 'experience_score'
    ):
        match_index[(m['candidate'], m['profile'])] = m

    rows: list[dict] = []
    apps_qs = CandidateProfile.objects.select_related('candidate', 'profile')
    for app in apps_qs:
        c = app.candidate
        p = app.profile

        skills_count = 0
        if isinstance(c.skills, list):
            skills_count = len(c.skills)
        elif isinstance(c.skills, str) and c.skills:
            skills_count = len([s for s in c.skills.split(',') if s.strip()])

        scores = eval_scores.get(app.candidate_id, [])
        avg_score = (sum(scores) / len(scores)) if scores else 0.0

        match = match_index.get((app.candidate_id, app.profile_id))
        tech_score = to_float(match.get('technical_skills_score') if match else None)
        exp_score = to_float(match.get('experience_score') if match else None)

        sal_min = to_float(c.salary_expectation_min)
        sal_max = to_float(c.salary_expectation_max)
        if sal_min and sal_max:
            salary_mid = (sal_min + sal_max) / 2
        else:
            salary_mid = sal_min or sal_max

        rows.append({
            'years_experience': to_float(c.years_of_experience),
            'education_level': encode_edu(c.education_level),
            'skills_count': skills_count,
            'salary_expectation': salary_mid / 1000,
            'eval_avg_score': avg_score,
            'technical_score': tech_score,
            'experience_score': exp_score,
            'match_percentage': to_float(app.match_percentage),
        })
    return rows


def _step_selection(params: dict) -> tuple[list[dict], dict]:
    started = time.perf_counter()
    rows = _build_candidate_rows()
    return rows, _step(
        KDD_STEP_SELECTION, started,
        rows_in=0,
        rows_out=len(rows),
        notes='Selección de candidatos con aplicaciones (CandidateProfile).',
    )


def _step_cleaning(rows: list[dict], strategy: str) -> tuple[list[dict], dict]:
    started = time.perf_counter()
    in_count = len(rows)
    result = apply_null_strategy(
        rows,
        critical_fields=['match_percentage'],
        strategy=strategy,
    )
    return result.rows, _step(
        KDD_STEP_CLEANING, started,
        rows_in=in_count,
        rows_out=len(result.rows),
        null_strategy=strategy,
        dropped=result.dropped_count,
        imputed_fields=result.imputed_fields,
        flagged=result.flagged_rows,
    )


def _step_transformation(rows: list[dict]) -> tuple[list[dict], dict]:
    started = time.perf_counter()
    # Mini feature engineering: nada destructivo, sólo cast seguro y
    # asegura que todos los floats existan.
    feature_keys = [
        'years_experience', 'education_level', 'skills_count',
        'salary_expectation', 'eval_avg_score',
        'technical_score', 'experience_score',
    ]
    for r in rows:
        for k in feature_keys:
            try:
                r[k] = float(r.get(k) or 0)
            except (TypeError, ValueError):
                r[k] = 0.0
    return rows, _step(
        KDD_STEP_TRANSFORMATION, started,
        rows_in=len(rows),
        rows_out=len(rows),
        feature_keys=feature_keys,
        notes='Casting a float + relleno con 0 para features faltantes.',
    )


def _step_mining(rows: list[dict], algorithm: str, params: dict) -> tuple[Any, dict]:
    """
    Ejecuta el algoritmo elegido en local con sklearn para mantener el
    pipeline 100% portable (sin requerir Spark inicializado).
    """
    started = time.perf_counter()

    if not rows or len(rows) < 4:
        return None, _step(
            KDD_STEP_MINING, started,
            rows_in=len(rows),
            algorithm=algorithm,
            error='Datos insuficientes (<4 filas).',
        )

    try:
        import numpy as np  # type: ignore
        import pandas as pd  # type: ignore
    except ImportError:  # pragma: no cover
        return None, _step(
            KDD_STEP_MINING, started, algorithm=algorithm,
            error='pandas/numpy no disponibles.',
        )

    df = pd.DataFrame(rows)
    feature_cols = [
        'years_experience', 'education_level', 'skills_count',
        'salary_expectation', 'eval_avg_score',
        'technical_score', 'experience_score',
    ]
    X = df[feature_cols].values

    if algorithm == 'regression':
        from sklearn.linear_model import LinearRegression
        from sklearn.metrics import r2_score
        y = df['match_percentage'].values
        model = LinearRegression().fit(X, y)
        score = r2_score(y, model.predict(X))
        result: Any = {
            'coefficients': dict(zip(feature_cols, [round(float(c), 4) for c in model.coef_])),
            'intercept': round(float(model.intercept_), 4),
            'r2': round(float(score), 4),
        }
    elif algorithm == 'decision_tree':
        from sklearn.tree import DecisionTreeClassifier
        from sklearn.metrics import accuracy_score
        y = (df['match_percentage'] > df['match_percentage'].median()).astype(int).values
        model = DecisionTreeClassifier(max_depth=4, random_state=42).fit(X, y)
        score = accuracy_score(y, model.predict(X))
        result = {
            'accuracy': round(float(score), 4),
            'feature_importances': dict(zip(
                feature_cols,
                [round(float(v), 4) for v in model.feature_importances_]
            )),
        }
    elif algorithm == 'kmeans':
        from sklearn.cluster import KMeans
        from sklearn.metrics import silhouette_score
        k = max(2, min(int(params.get('k', 3)), 6))
        if len(rows) < k * 2:
            return None, _step(
                KDD_STEP_MINING, started, algorithm=algorithm,
                error=f'Datos insuficientes para k={k}.',
            )
        model = KMeans(n_clusters=k, n_init=10, random_state=42).fit(X)
        labels = model.labels_
        sil = silhouette_score(X, labels) if len(set(labels)) > 1 else 0.0
        result = {
            'k': k,
            'silhouette': round(float(sil), 4),
            'cluster_sizes': {int(c): int((labels == c).sum()) for c in set(labels)},
        }
    elif algorithm == 'quality_only':
        result = {'note': 'Sin mining; pipeline ejecutado para auditar calidad.'}
    else:
        return None, _step(
            KDD_STEP_MINING, started, algorithm=algorithm,
            error=f'Algoritmo no soportado: {algorithm}',
        )

    return result, _step(
        KDD_STEP_MINING, started,
        rows_in=len(rows),
        algorithm=algorithm,
        result=result,
    )


def _step_evaluation(mining_result: Any, algorithm: str) -> dict:
    started = time.perf_counter()
    grade = 'n/a'
    if isinstance(mining_result, dict):
        if 'r2' in mining_result:
            r2 = mining_result['r2']
            grade = (
                'Excelente' if r2 > 0.9
                else 'Bueno' if r2 > 0.7
                else 'Aceptable' if r2 > 0.5
                else 'Pobre'
            )
        elif 'accuracy' in mining_result:
            acc = mining_result['accuracy']
            grade = (
                'Excelente' if acc > 0.9
                else 'Bueno' if acc > 0.75
                else 'Aceptable' if acc > 0.6
                else 'Pobre'
            )
        elif 'silhouette' in mining_result:
            sil = mining_result['silhouette']
            grade = (
                'Excelente' if sil > 0.5
                else 'Aceptable' if sil > 0.2
                else 'Débil'
            )
    return _step(
        KDD_STEP_EVALUATION, started,
        algorithm=algorithm,
        grade=grade,
    )


def run_kdd_pipeline(
    *,
    algorithm: str = 'quality_only',
    null_strategy: str = NullStrategy.KEEP.value,
    params: dict | None = None,
    triggered_by=None,
) -> KDDRun:
    """
    Ejecuta los 5 pasos KDD y devuelve un KDDRun persistido.
    Nunca lanza: cualquier error se captura y queda en summary.
    """
    params = params or {}
    run = KDDRun.objects.create(
        entity=ENTITY_CANDIDATE,
        algorithm=algorithm,
        status=JOB_STATUS_RUNNING,
        null_strategy=null_strategy,
        params=params,
        triggered_by=triggered_by,
    )

    start = time.perf_counter()
    step_results: list[dict] = []

    try:
        rows, step1 = _step_selection(params)
        step_results.append(step1)

        rows, step2 = _step_cleaning(rows, null_strategy)
        step_results.append(step2)

        rows, step3 = _step_transformation(rows)
        step_results.append(step3)

        mining_result, step4 = _step_mining(rows, algorithm, params)
        step_results.append(step4)

        step5 = _step_evaluation(mining_result, algorithm)
        step_results.append(step5)

        run.step_results = step_results
        run.summary = {
            'algorithm': algorithm,
            'null_strategy': null_strategy,
            'rows_final': len(rows),
            'grade': step5.get('grade', 'n/a'),
            'mining_result': mining_result if isinstance(mining_result, dict) else None,
        }
        run.status = JOB_STATUS_COMPLETED
    except Exception as exc:
        logger.exception('KDDRun falló')
        run.summary = {'error': str(exc)}
        run.status = JOB_STATUS_FAILED
        run.step_results = step_results

    run.finished_at = timezone.now()
    run.elapsed_seconds = round(time.perf_counter() - start, 3)
    run.save()
    return run
