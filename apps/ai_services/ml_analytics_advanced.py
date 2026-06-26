"""
Módulo Avanzado de Machine Learning Analytics para Reclutamiento.

Integra 4 algoritmos adicionales de la materia de Big Data / ML:
  1. Random Forest (Bosque Aleatorio) — clasificación por ensemble
  2. K-Means Clustering — segmentación de candidatos en pools de talento
  3. PCA (Análisis de Componentes Principales) — visualización 2D del panorama
  4. Red Neuronal (MLP) — predicción avanzada con perceptrón multicapa

Usa scikit-learn y pandas sobre los datos del sistema de reclutamiento.
"""

import numpy as np
import pandas as pd
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from sklearn.ensemble import RandomForestClassifier
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, confusion_matrix, classification_report,
    silhouette_score,
)

from apps.candidates.models import Candidate, CandidateProfile
from apps.ai_services.models import CandidateProfileMatching
from apps.evaluations.models import CandidateEvaluation


# ════════════════════════════════════════════════════════════════════
# Utilidades compartidas
# ════════════════════════════════════════════════════════════════════

EDUCATION_LEVELS = {
    'none': 0, 'high_school': 1, 'preparatoria': 1,
    'technical': 2, 'tecnico': 2,
    'bachelor': 3, 'licenciatura': 3, 'university': 3,
    'master': 4, 'maestria': 4,
    'doctorate': 5, 'doctorado': 5, 'phd': 5,
}

FEATURE_COLS = [
    'years_experience', 'education_level', 'skills_count',
    'salary_expectation', 'eval_avg_score',
    'technical_score', 'experience_score',
]

FEATURE_LABELS = {
    'years_experience': 'Años de Experiencia',
    'education_level': 'Nivel Educativo',
    'skills_count': 'Cant. Habilidades',
    'salary_expectation': 'Expectativa Salarial (k)',
    'eval_avg_score': 'Prom. Evaluaciones',
    'technical_score': 'Score Técnico',
    'experience_score': 'Score Experiencia',
    'match_percentage': '% Match',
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


def _build_candidate_dataframe():
    """
    Construye un DataFrame con features de todos los candidatos
    que tienen aplicaciones (CandidateProfile).
    Reutilizado por los 4 algoritmos.
    """
    applications = CandidateProfile.objects.select_related(
        'candidate', 'profile'
    )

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

        positive_statuses = {
            'qualified', 'interview', 'offer', 'hired', 'offered',
            'interviewed', 'shortlisted', 'interview_scheduled',
        }
        label = 1 if app.status in positive_statuses else 0

        rows.append({
            'years_experience': _safe_float(c.years_of_experience),
            'education_level': _encode_education(c.education_level),
            'skills_count': skills_count,
            'salary_expectation': salary_mid / 1000,
            'eval_avg_score': avg_score,
            'technical_score': tech_score,
            'experience_score': exp_score,
            'match_percentage': _safe_float(app.match_percentage),
            'label': label,
            'candidate_name': f'{c.first_name} {c.last_name}',
            'status': app.status,
            'profile_title': p.position_title if p else 'N/A',
        })

    return pd.DataFrame(rows) if rows else pd.DataFrame()


# ════════════════════════════════════════════════════════════════════
# 1) RANDOM FOREST (Bosque Aleatorio)
#    Ensemble de árboles para clasificación de candidatos.
#    Compara con árbol individual, muestra importancia de features.
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def random_forest_analysis(request):
    """
    Entrena un RandomForestClassifier para clasificar candidatos
    como Recomendado (1) o No Recomendado (0).

    Incluye:
    - Accuracy y comparación con árbol de decisión simple
    - Feature importances del bosque
    - Validación cruzada (5-fold)
    - OOB Score (Out-of-Bag)
    - Predicciones por candidato
    """
    df = _build_candidate_dataframe()

    if len(df) < 6:
        return Response({
            'error': 'Se necesitan al menos 6 candidatos con aplicaciones para entrenar el modelo.',
            'records_found': len(df),
        }, status=200)

    X = df[FEATURE_COLS].values
    y = df['label'].values

    # Escalar features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.2, random_state=42
    )

    # ── Random Forest ──
    rf = RandomForestClassifier(
        n_estimators=100,
        max_depth=5,
        random_state=42,
        oob_score=True,
    )
    rf.fit(X_train, y_train)
    y_pred = rf.predict(X_test)

    accuracy = accuracy_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred, labels=[0, 1])
    oob = rf.oob_score_

    # ── Validación Cruzada (5-fold) ──
    cv_scores = cross_val_score(rf, X_scaled, y, cv=min(5, len(df) // 2), scoring='accuracy')

    # ── Feature Importances ──
    importances = {}
    for i, col in enumerate(FEATURE_COLS):
        importances[col] = round(float(rf.feature_importances_[i]), 4)
    importances = dict(sorted(importances.items(), key=lambda x: x[1], reverse=True))

    # ── Predicciones con probabilidad ──
    y_pred_all = rf.predict(X_scaled)
    y_proba_all = rf.predict_proba(X_scaled)
    predictions = []
    for i, row in df.iterrows():
        prob_class = y_proba_all[i]
        predictions.append({
            'candidate': row['candidate_name'],
            'profile': row['profile_title'],
            'status': row['status'],
            'real_label': int(row['label']),
            'predicted_label': int(y_pred_all[i]),
            'real_class': 'Recomendado' if row['label'] == 1 else 'No Recomendado',
            'predicted_class': 'Recomendado' if y_pred_all[i] == 1 else 'No Recomendado',
            'confidence': round(float(max(prob_class)) * 100, 1),
            'prob_recommended': round(float(prob_class[1]) * 100, 1) if len(prob_class) > 1 else 0,
            'match_percentage': row['match_percentage'],
        })

    # ── Distribución ──
    class_distribution = {
        'recommended': int(np.sum(y == 1)),
        'not_recommended': int(np.sum(y == 0)),
    }

    # ── Comparación de precisión por número de árboles ──
    tree_progression = []
    for n in [1, 5, 10, 25, 50, 100]:
        temp_rf = RandomForestClassifier(n_estimators=n, max_depth=5, random_state=42)
        temp_rf.fit(X_train, y_train)
        temp_acc = accuracy_score(y_test, temp_rf.predict(X_test))
        tree_progression.append({
            'n_trees': n,
            'accuracy': round(float(temp_acc), 4),
        })

    return Response({
        'total_records': len(df),
        'train_size': len(X_train),
        'test_size': len(X_test),
        'feature_names': FEATURE_COLS,
        'accuracy': round(accuracy, 4),
        'oob_score': round(oob, 4),
        'cross_validation': {
            'mean': round(float(cv_scores.mean()), 4),
            'std': round(float(cv_scores.std()), 4),
            'scores': [round(float(s), 4) for s in cv_scores],
        },
        'confusion_matrix': {
            'true_negative': int(cm[0][0]) if cm.shape[0] > 0 else 0,
            'false_positive': int(cm[0][1]) if cm.shape[0] > 0 and cm.shape[1] > 1 else 0,
            'false_negative': int(cm[1][0]) if cm.shape[0] > 1 else 0,
            'true_positive': int(cm[1][1]) if cm.shape[0] > 1 and cm.shape[1] > 1 else 0,
        },
        'feature_importances': importances,
        'class_distribution': class_distribution,
        'tree_progression': tree_progression,
        'n_estimators': 100,
        'max_depth': 5,
        'predictions': predictions,
    })


# ════════════════════════════════════════════════════════════════════
# 2) K-MEANS CLUSTERING
#    Segmentación de candidatos en pools de talento.
#    Agrupación no supervisada para descubrir perfiles similares.
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def kmeans_clustering(request):
    """
    Aplica K-Means para agrupar candidatos en clusters (pools de talento).

    Incluye:
    - Silhouette Score (calidad del clustering)
    - Estadísticas por cluster (promedios de features)
    - Etiquetas descriptivas auto-generadas
    - Asignación de cada candidato a su cluster
    - Análisis de inercia para distintos K (método del codo)
    """
    n_clusters = int(request.query_params.get('k', 3))
    n_clusters = max(2, min(n_clusters, 5))

    df = _build_candidate_dataframe()

    if len(df) < n_clusters + 2:
        return Response({
            'error': f'Se necesitan al menos {n_clusters + 2} candidatos para crear {n_clusters} clusters.',
            'records_found': len(df),
        }, status=200)

    X = df[FEATURE_COLS].values

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # ── K-Means ──
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = kmeans.fit_predict(X_scaled)
    df['cluster'] = labels

    # ── Silhouette Score ──
    sil_score = silhouette_score(X_scaled, labels) if n_clusters < len(df) else 0.0

    # ── Estadísticas por cluster ──
    cluster_stats = []
    for k in range(n_clusters):
        cluster_df = df[df['cluster'] == k]
        stats = {
            'cluster_id': k,
            'count': int(len(cluster_df)),
            'avg_years_experience': round(float(cluster_df['years_experience'].mean()), 1),
            'avg_education_level': round(float(cluster_df['education_level'].mean()), 1),
            'avg_skills_count': round(float(cluster_df['skills_count'].mean()), 1),
            'avg_salary_expectation': round(float(cluster_df['salary_expectation'].mean()), 1),
            'avg_eval_score': round(float(cluster_df['eval_avg_score'].mean()), 1),
            'avg_technical_score': round(float(cluster_df['technical_score'].mean()), 1),
            'avg_experience_score': round(float(cluster_df['experience_score'].mean()), 1),
            'avg_match_percentage': round(float(cluster_df['match_percentage'].mean()), 1),
            'pct_recommended': round(float(cluster_df['label'].mean()) * 100, 1),
        }

        # ── Etiqueta descriptiva auto-generada ──
        if stats['avg_match_percentage'] >= 70 and stats['avg_years_experience'] >= 5:
            stats['label'] = 'Senior / Alto Potencial'
            stats['color'] = '#10b981'
            stats['recommendation'] = 'Candidatos ideales para posiciones senior y liderazgo.'
        elif stats['avg_match_percentage'] >= 50 and stats['avg_skills_count'] >= 5:
            stats['label'] = 'Perfil Técnico Sólido'
            stats['color'] = '#3b82f6'
            stats['recommendation'] = 'Buenos candidatos técnicos, considerar para roles especializados.'
        elif stats['avg_years_experience'] <= 2 and stats['avg_education_level'] >= 3:
            stats['label'] = 'Talento Emergente'
            stats['color'] = '#f59e0b'
            stats['recommendation'] = 'Recién egresados con formación sólida, ideales para programas trainee.'
        elif stats['avg_match_percentage'] < 40:
            stats['label'] = 'Requiere Desarrollo'
            stats['color'] = '#ef4444'
            stats['recommendation'] = 'Perfiles con gaps importantes, evaluar programas de capacitación.'
        else:
            stats['label'] = 'Perfil Intermedio'
            stats['color'] = '#8b5cf6'
            stats['recommendation'] = 'Candidatos con potencial, necesitan evaluación individual detallada.'

        cluster_stats.append(stats)

    # ── Asignación de candidatos ──
    assignments = []
    for i, row in df.iterrows():
        assignments.append({
            'candidate': row['candidate_name'],
            'profile': row['profile_title'],
            'cluster': int(row['cluster']),
            'cluster_label': cluster_stats[int(row['cluster'])]['label'],
            'match_percentage': row['match_percentage'],
            'years_experience': row['years_experience'],
            'skills_count': int(row['skills_count']),
            'status': row['status'],
        })

    # ── Método del codo (inercia para K=2..6) ──
    elbow_data = []
    max_k = min(6, len(df) - 1)
    for k in range(2, max_k + 1):
        temp_km = KMeans(n_clusters=k, random_state=42, n_init=10)
        temp_km.fit(X_scaled)
        temp_sil = silhouette_score(X_scaled, temp_km.labels_) if k < len(df) else 0
        elbow_data.append({
            'k': k,
            'inertia': round(float(temp_km.inertia_), 2),
            'silhouette': round(float(temp_sil), 4),
        })

    return Response({
        'total_records': len(df),
        'n_clusters': n_clusters,
        'silhouette_score': round(float(sil_score), 4),
        'feature_names': FEATURE_COLS,
        'clusters': cluster_stats,
        'assignments': assignments,
        'elbow_data': elbow_data,
    })


# ════════════════════════════════════════════════════════════════════
# 3) PCA (Análisis de Componentes Principales)
#    Reducción de dimensionalidad para visualizar candidatos en 2D.
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def pca_analysis(request):
    """
    Aplica PCA para reducir las features de candidatos a 2 dimensiones.

    Incluye:
    - Varianza explicada por componente
    - Scatter 2D de candidatos coloreados por status
    - Loading vectors (qué features contribuyen a cada componente)
    - Top features por componente principal
    """
    df = _build_candidate_dataframe()

    if len(df) < 4:
        return Response({
            'error': 'Se necesitan al menos 4 candidatos para aplicar PCA.',
            'records_found': len(df),
        }, status=200)

    X = df[FEATURE_COLS].values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # ── PCA a N componentes ──
    n_components = min(len(FEATURE_COLS), len(df))
    pca_full = PCA(n_components=n_components)
    pca_full.fit(X_scaled)

    # ── PCA a 2D para scatter ──
    pca_2d = PCA(n_components=2)
    X_2d = pca_2d.fit_transform(X_scaled)

    # ── Varianza explicada ──
    variance_explained = []
    cumulative = 0
    for i, var in enumerate(pca_full.explained_variance_ratio_):
        cumulative += float(var)
        variance_explained.append({
            'component': i + 1,
            'variance': round(float(var) * 100, 2),
            'cumulative': round(cumulative * 100, 2),
        })

    # ── Loading vectors (contribución de cada feature a PC1 y PC2) ──
    loadings = []
    for i, col in enumerate(FEATURE_COLS):
        loadings.append({
            'feature': col,
            'pc1': round(float(pca_2d.components_[0][i]), 4),
            'pc2': round(float(pca_2d.components_[1][i]), 4),
            'magnitude': round(float(np.sqrt(
                pca_2d.components_[0][i] ** 2 + pca_2d.components_[1][i] ** 2
            )), 4),
        })
    loadings.sort(key=lambda x: x['magnitude'], reverse=True)

    # ── Top features por componente ──
    pc1_top = sorted(
        [(col, abs(float(pca_2d.components_[0][i]))) for i, col in enumerate(FEATURE_COLS)],
        key=lambda x: x[1], reverse=True
    )
    pc2_top = sorted(
        [(col, abs(float(pca_2d.components_[1][i]))) for i, col in enumerate(FEATURE_COLS)],
        key=lambda x: x[1], reverse=True
    )

    # ── Scatter data (candidatos en 2D) ──
    scatter_points = []
    for i, row in df.iterrows():
        scatter_points.append({
            'candidate': row['candidate_name'],
            'profile': row['profile_title'],
            'x': round(float(X_2d[i][0]), 4),
            'y': round(float(X_2d[i][1]), 4),
            'label': int(row['label']),
            'class': 'Recomendado' if row['label'] == 1 else 'No Recomendado',
            'match_percentage': row['match_percentage'],
            'status': row['status'],
        })

    return Response({
        'total_records': len(df),
        'n_features': len(FEATURE_COLS),
        'n_components': n_components,
        'feature_names': FEATURE_COLS,
        'variance_explained': variance_explained,
        'total_variance_2d': round(float(
            pca_2d.explained_variance_ratio_.sum() * 100
        ), 2),
        'loadings': loadings,
        'top_features': {
            'pc1': [{'feature': f, 'weight': round(w, 4)} for f, w in pc1_top[:3]],
            'pc2': [{'feature': f, 'weight': round(w, 4)} for f, w in pc2_top[:3]],
        },
        'scatter_data': scatter_points,
    })


# ════════════════════════════════════════════════════════════════════
# 4) RED NEURONAL (MLP — Perceptrón Multicapa)
#    Clasificación avanzada con red neuronal artificial.
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def neural_network_analysis(request):
    """
    Entrena un MLPClassifier (perceptrón multicapa) para clasificar
    candidatos como Recomendado o No Recomendado.

    Incluye:
    - Arquitectura de la red (capas y neuronas)
    - Curva de pérdida durante entrenamiento
    - Accuracy y validación cruzada
    - Comparación con otros modelos (RF, DT)
    - Predicciones con probabilidad
    """
    df = _build_candidate_dataframe()

    if len(df) < 6:
        return Response({
            'error': 'Se necesitan al menos 6 candidatos para entrenar la red neuronal.',
            'records_found': len(df),
        }, status=200)

    X = df[FEATURE_COLS].values
    y = df['label'].values

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.2, random_state=42
    )

    # ── Red Neuronal (MLP) ──
    # Arquitectura: 7 inputs → 64 → 32 → 16 → 2 outputs
    mlp = MLPClassifier(
        hidden_layer_sizes=(64, 32, 16),
        activation='relu',
        solver='adam',
        max_iter=500,
        random_state=42,
        early_stopping=True,
        validation_fraction=0.15,
        learning_rate='adaptive',
    )
    mlp.fit(X_train, y_train)
    y_pred = mlp.predict(X_test)

    accuracy = accuracy_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred, labels=[0, 1])

    # ── Validación cruzada ──
    cv_scores = cross_val_score(
        MLPClassifier(
            hidden_layer_sizes=(64, 32, 16),
            activation='relu',
            solver='adam',
            max_iter=500,
            random_state=42,
            early_stopping=True,
            validation_fraction=0.15,
            learning_rate='adaptive',
        ),
        X_scaled, y,
        cv=min(5, len(df) // 2),
        scoring='accuracy'
    )

    # ── Curva de pérdida ──
    loss_curve = []
    if hasattr(mlp, 'loss_curve_'):
        step = max(1, len(mlp.loss_curve_) // 50)
        for i in range(0, len(mlp.loss_curve_), step):
            loss_curve.append({
                'epoch': i + 1,
                'loss': round(float(mlp.loss_curve_[i]), 6),
            })
        if len(mlp.loss_curve_) - 1 not in range(0, len(mlp.loss_curve_), step):
            loss_curve.append({
                'epoch': len(mlp.loss_curve_),
                'loss': round(float(mlp.loss_curve_[-1]), 6),
            })

    # ── Comparación con otros modelos ──
    from sklearn.tree import DecisionTreeClassifier
    from sklearn.ensemble import RandomForestClassifier as RFC

    dt = DecisionTreeClassifier(max_depth=4, random_state=42)
    dt.fit(X_train, y_train)
    dt_acc = accuracy_score(y_test, dt.predict(X_test))

    rf = RFC(n_estimators=100, max_depth=5, random_state=42)
    rf.fit(X_train, y_train)
    rf_acc = accuracy_score(y_test, rf.predict(X_test))

    model_comparison = [
        {'model': 'Árbol de Decisión', 'accuracy': round(float(dt_acc), 4), 'icon': 'tree'},
        {'model': 'Bosque Aleatorio', 'accuracy': round(float(rf_acc), 4), 'icon': 'forest'},
        {'model': 'Red Neuronal (MLP)', 'accuracy': round(float(accuracy), 4), 'icon': 'brain'},
    ]

    # ── Predicciones ──
    y_pred_all = mlp.predict(X_scaled)
    y_proba_all = mlp.predict_proba(X_scaled)
    predictions = []
    for i, row in df.iterrows():
        prob_class = y_proba_all[i]
        predictions.append({
            'candidate': row['candidate_name'],
            'profile': row['profile_title'],
            'status': row['status'],
            'real_label': int(row['label']),
            'predicted_label': int(y_pred_all[i]),
            'real_class': 'Recomendado' if row['label'] == 1 else 'No Recomendado',
            'predicted_class': 'Recomendado' if y_pred_all[i] == 1 else 'No Recomendado',
            'confidence': round(float(max(prob_class)) * 100, 1),
            'prob_recommended': round(float(prob_class[1]) * 100, 1) if len(prob_class) > 1 else 0,
        })

    # ── Arquitectura ──
    architecture = {
        'input_layer': len(FEATURE_COLS),
        'hidden_layers': list(mlp.hidden_layer_sizes) if hasattr(mlp.hidden_layer_sizes, '__iter__') else [mlp.hidden_layer_sizes],
        'output_layer': mlp.n_outputs_ if hasattr(mlp, 'n_outputs_') else 2,
        'activation': mlp.activation,
        'solver': mlp.solver,
        'total_params': sum(
            w.size for w in mlp.coefs_
        ) + sum(
            b.size for b in mlp.intercepts_
        ) if hasattr(mlp, 'coefs_') else 0,
        'n_iterations': mlp.n_iter_,
    }

    class_distribution = {
        'recommended': int(np.sum(y == 1)),
        'not_recommended': int(np.sum(y == 0)),
    }

    return Response({
        'total_records': len(df),
        'train_size': len(X_train),
        'test_size': len(X_test),
        'feature_names': FEATURE_COLS,
        'accuracy': round(accuracy, 4),
        'cross_validation': {
            'mean': round(float(cv_scores.mean()), 4),
            'std': round(float(cv_scores.std()), 4),
            'scores': [round(float(s), 4) for s in cv_scores],
        },
        'confusion_matrix': {
            'true_negative': int(cm[0][0]) if cm.shape[0] > 0 else 0,
            'false_positive': int(cm[0][1]) if cm.shape[0] > 0 and cm.shape[1] > 1 else 0,
            'false_negative': int(cm[1][0]) if cm.shape[0] > 1 else 0,
            'true_positive': int(cm[1][1]) if cm.shape[0] > 1 and cm.shape[1] > 1 else 0,
        },
        'architecture': architecture,
        'loss_curve': loss_curve,
        'model_comparison': model_comparison,
        'class_distribution': class_distribution,
        'predictions': predictions,
    })
