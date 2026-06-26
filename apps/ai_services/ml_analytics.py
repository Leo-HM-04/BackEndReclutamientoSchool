"""
Módulo de Machine Learning Analytics para Reclutamiento.

Integra conceptos vistos en clase:
  1. Regresión (Lineal, Ridge, Lasso) — predicción de scores de candidatos
  2. Árbol de Decisión — clasificación de candidatos como Recomendado / No Recomendado

Basado en las prácticas de la materia de Big Data / Machine Learning,
adaptadas al dominio de reclutamiento usando scikit-learn en lugar de PySpark.
"""

import numpy as np
import pandas as pd
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    r2_score, mean_absolute_error, mean_squared_error,
    accuracy_score, confusion_matrix, classification_report,
)
from sklearn.preprocessing import LabelEncoder

from apps.candidates.models import Candidate, CandidateProfile
from apps.ai_services.models import CandidateProfileMatching
from apps.evaluations.models import CandidateEvaluation


# ════════════════════════════════════════════════════════════════════
# Utilidades
# ════════════════════════════════════════════════════════════════════

EDUCATION_LEVELS = {
    'none': 0, 'high_school': 1, 'preparatoria': 1,
    'technical': 2, 'tecnico': 2,
    'bachelor': 3, 'licenciatura': 3, 'university': 3,
    'master': 4, 'maestria': 4,
    'doctorate': 5, 'doctorado': 5, 'phd': 5,
}


def _encode_education(level: str) -> int:
    if not level:
        return 0
    return EDUCATION_LEVELS.get(level.lower().strip(), 1)


def _safe_float(val, default=0.0):
    try:
        return float(val) if val is not None else default
    except (TypeError, ValueError):
        return default


# ════════════════════════════════════════════════════════════════════
# 1) MODELOS DE REGRESIÓN
#    Adaptación de 03_regresion_analytics.py (clase)
#    Compara Lineal, Ridge y Lasso para predecir match_percentage
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def regression_analysis(request):
    """
    Entrena 3 modelos de regresión sobre datos de candidatos
    para predecir el porcentaje de match con perfiles.

    Features: years_of_experience, education_level, salary_expectation,
              skills_count, evaluations_avg_score
    Target:   match_percentage (de CandidateProfile)

    Retorna R², MAE, coeficientes de cada modelo y predicciones vs reales.
    Equivalente a la práctica de clase con LinearRegression, Ridge y Lasso.
    """

    # ── Recopilación de datos ──
    applications = CandidateProfile.objects.select_related(
        'candidate', 'profile'
    ).exclude(match_percentage__isnull=True).exclude(match_percentage=0)

    rows = []
    for app in applications:
        c = app.candidate
        p = app.profile

        skills_count = 0
        if isinstance(c.skills, list):
            skills_count = len(c.skills)
        elif isinstance(c.skills, str) and c.skills:
            skills_count = len([s for s in c.skills.split(',') if s.strip()])

        evals = CandidateEvaluation.objects.filter(
            candidate=c, final_score__isnull=False
        )
        avg_score = 0.0
        if evals.exists():
            scores = [_safe_float(e.final_score) for e in evals]
            avg_score = sum(scores) / len(scores) if scores else 0.0

        matchings = CandidateProfileMatching.objects.filter(
            candidate=c, profile=p
        ).first()
        tech_score = _safe_float(matchings.technical_skills_score) if matchings else 0.0
        exp_score = _safe_float(matchings.experience_score) if matchings else 0.0

        salary_mid = 0.0
        sal_min = _safe_float(c.salary_expectation_min)
        sal_max = _safe_float(c.salary_expectation_max)
        if sal_min or sal_max:
            salary_mid = (sal_min + sal_max) / 2 if sal_min and sal_max else (sal_min or sal_max)

        rows.append({
            'years_experience': _safe_float(c.years_of_experience),
            'education_level': _encode_education(c.education_level),
            'skills_count': skills_count,
            'salary_expectation': salary_mid / 1000,  # escalar a miles
            'eval_avg_score': avg_score,
            'technical_score': tech_score,
            'experience_score': exp_score,
            'match_percentage': _safe_float(app.match_percentage),
            'candidate_name': f'{c.first_name} {c.last_name}',
        })

    if len(rows) < 4:
        return Response({
            'error': 'Se necesitan al menos 4 registros con match_percentage para entrenar modelos.',
            'records_found': len(rows),
        }, status=200)

    df = pd.DataFrame(rows)

    feature_cols = [
        'years_experience', 'education_level', 'skills_count',
        'salary_expectation', 'eval_avg_score',
        'technical_score', 'experience_score',
    ]
    X = df[feature_cols].values
    y = df['match_percentage'].values

    # ── División 80/20 (igual que en clase) ──
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # ── Entrenamiento de 3 modelos (como en clase) ──
    models = {
        'Regresión Lineal': LinearRegression(),
        'Ridge (α=1.0)': Ridge(alpha=1.0),
        'Lasso (α=0.5)': Lasso(alpha=0.5),
    }

    results = {}
    best_model_name = None
    best_r2 = -999

    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        r2 = r2_score(y_test, y_pred)
        mae = mean_absolute_error(y_test, y_pred)
        rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))

        coefs = {}
        for i, col in enumerate(feature_cols):
            coefs[col] = round(float(model.coef_[i]), 4)

        results[name] = {
            'r2': round(r2, 4),
            'mae': round(mae, 4),
            'rmse': round(rmse, 4),
            'intercept': round(float(model.intercept_), 4),
            'coefficients': coefs,
        }

        if r2 > best_r2:
            best_r2 = r2
            best_model_name = name

    # ── Predicciones del mejor modelo para gráfica ──
    best_model = models[best_model_name]
    y_pred_all = best_model.predict(X)
    scatter_data = []
    for i, row in df.iterrows():
        scatter_data.append({
            'candidate': row['candidate_name'],
            'real': round(float(row['match_percentage']), 1),
            'predicted': round(float(y_pred_all[i]), 1),
            'years_experience': row['years_experience'],
            'education_level': row['education_level'],
        })

    return Response({
        'total_records': len(rows),
        'train_size': len(X_train),
        'test_size': len(X_test),
        'feature_names': feature_cols,
        'models': results,
        'best_model': best_model_name,
        'predictions': scatter_data,
    })


# ════════════════════════════════════════════════════════════════════
# 2) ÁRBOL DE DECISIÓN
#    Adaptación de 04_arboldedecision.py (clase)
#    Clasifica candidatos como Recomendado (1) o No Recomendado (0)
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def decision_tree_analysis(request):
    """
    Entrena un DecisionTreeClassifier para clasificar candidatos.

    Features: years_of_experience, education_level, skills_count, match_percentage,
              eval_avg_score, technical_score, experience_score
    Label:    1 si status in (qualified, interview, offer, hired) — Recomendado
              0 si status in (new, screening, rejected, withdrawn) — No Recomendado

    Retorna accuracy, confusion matrix, feature importances,
    reglas del árbol y predicciones.
    Equivalente a la práctica de clase con DecisionTreeClassifier.
    """

    applications = CandidateProfile.objects.select_related(
        'candidate', 'profile'
    )

    rows = []
    for app in applications:
        c = app.candidate

        skills_count = 0
        if isinstance(c.skills, list):
            skills_count = len(c.skills)
        elif isinstance(c.skills, str) and c.skills:
            skills_count = len([s for s in c.skills.split(',') if s.strip()])

        evals = CandidateEvaluation.objects.filter(
            candidate=c, final_score__isnull=False
        )
        avg_score = 0.0
        if evals.exists():
            scores = [_safe_float(e.final_score) for e in evals]
            avg_score = sum(scores) / len(scores) if scores else 0.0

        matchings = CandidateProfileMatching.objects.filter(
            candidate=c, profile=app.profile
        ).first()
        tech_score = _safe_float(matchings.technical_skills_score) if matchings else 0.0
        exp_score = _safe_float(matchings.experience_score) if matchings else 0.0

        # Label: 1 = Recomendado, 0 = No Recomendado
        positive_statuses = {
            'qualified', 'interview', 'offer', 'hired', 'offered',
            'interviewed', 'shortlisted', 'interview_scheduled',
        }
        label = 1 if app.status in positive_statuses else 0

        rows.append({
            'years_experience': _safe_float(c.years_of_experience),
            'education_level': _encode_education(c.education_level),
            'skills_count': skills_count,
            'match_percentage': _safe_float(app.match_percentage),
            'eval_avg_score': avg_score,
            'technical_score': tech_score,
            'experience_score': exp_score,
            'label': label,
            'candidate_name': f'{c.first_name} {c.last_name}',
            'status': app.status,
        })

    if len(rows) < 4:
        return Response({
            'error': 'Se necesitan al menos 4 aplicaciones para entrenar el modelo.',
            'records_found': len(rows),
        }, status=200)

    df = pd.DataFrame(rows)

    feature_cols = [
        'years_experience', 'education_level', 'skills_count',
        'match_percentage', 'eval_avg_score',
        'technical_score', 'experience_score',
    ]
    X = df[feature_cols].values
    y = df['label'].values

    # ── División 80/20 (igual que en clase) ──
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # ── Entrenamiento del árbol de decisión (como en clase, maxDepth=4) ──
    dt = DecisionTreeClassifier(
        max_depth=4,
        random_state=42,
    )
    dt.fit(X_train, y_train)

    y_pred = dt.predict(X_test)

    # ── Métricas (accuracy como en clase) ──
    accuracy = accuracy_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred, labels=[0, 1])

    # ── Feature importances ──
    importances = {}
    for i, col in enumerate(feature_cols):
        importances[col] = round(float(dt.feature_importances_[i]), 4)
    importances = dict(sorted(importances.items(), key=lambda x: x[1], reverse=True))

    # ── Reglas del árbol (equivalente a model.toDebugString en Spark) ──
    tree_rules = export_text(
        dt,
        feature_names=feature_cols,
        max_depth=4,
    )

    # ── Predicciones para visualización ──
    y_pred_all = dt.predict(X)
    predictions = []
    for i, row in df.iterrows():
        predictions.append({
            'candidate': row['candidate_name'],
            'status': row['status'],
            'real_label': int(row['label']),
            'predicted_label': int(y_pred_all[i]),
            'real_class': 'Recomendado' if row['label'] == 1 else 'No Recomendado',
            'predicted_class': 'Recomendado' if y_pred_all[i] == 1 else 'No Recomendado',
            'match_percentage': row['match_percentage'],
        })

    # ── Distribución de clases ──
    class_distribution = {
        'recommended': int(np.sum(y == 1)),
        'not_recommended': int(np.sum(y == 0)),
    }

    return Response({
        'total_records': len(rows),
        'train_size': len(X_train),
        'test_size': len(X_test),
        'feature_names': feature_cols,
        'accuracy': round(accuracy, 4),
        'confusion_matrix': {
            'true_negative': int(cm[0][0]) if cm.shape[0] > 0 else 0,
            'false_positive': int(cm[0][1]) if cm.shape[0] > 0 and cm.shape[1] > 1 else 0,
            'false_negative': int(cm[1][0]) if cm.shape[0] > 1 else 0,
            'true_positive': int(cm[1][1]) if cm.shape[0] > 1 and cm.shape[1] > 1 else 0,
        },
        'feature_importances': importances,
        'tree_rules': tree_rules,
        'class_distribution': class_distribution,
        'max_depth': 4,
        'predictions': predictions,
    })
