from __future__ import annotations

import json
import os

from functools import lru_cache

from typing import Any, Dict, List


import joblib

import numpy as np

import pandas as pd

from sqlalchemy.orm import Session


from app.ml.feature_builder import build_student_features

from app.models.opportunity import Opportunity

from app.models.profile import StudentProfile


# ============================================================
# PATHS
# ============================================================


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ML_DIR = os.path.join(BASE_DIR, "ml")
MODEL_DIR = os.path.join(ML_DIR, "saved_models")

DEMO_MODEL_DIR = os.path.join(MODEL_DIR, "demo")
REAL_MODEL_DIR = os.path.join(MODEL_DIR, "real")


# ============================================================
# MODEL NAMES
# ============================================================


MODEL_DISPLAY_NAMES = {
    "linear_regression": "Linear Regression",
    "logistic_regression": "Logistic Regression",
    "knn": "KNN",
    "decision_tree": "Decision Tree",
    "random_forest": "Random Forest",
    "kmeans": "K-Means",
}


# ============================================================
# FEATURES USED BY EXISTING TRAINED MODELS
# ============================================================


CLASSIFICATION_FEATURES = [
    "cgpa",
    "cgpa_missing",
    "year_of_study",
    "profile_completion",
    "student_skill_count",
    "verified_skill_count",
    "average_proficiency",
    "project_count",
    "technology_count",
    "minimum_cgpa",
    "cgpa_eligible",
    "department_match",
    "required_skill_count",
    "matched_skill_count",
    "missing_skill_count",
    "skill_coverage",
    "weighted_skill_match",
    "mandatory_coverage",
    "mandatory_skill_count",
    "department",
    "preferred_role",
    "preferred_location",
    "opportunity_type",
    "work_mode",
    "industry",
    "opportunity_role",
]


CLUSTER_FEATURES = [
    "cgpa",
    "student_skill_count",
    "verified_skill_count",
    "average_proficiency",
    "project_count",
    "technology_count",
]


# ============================================================
# SAFE HELPERS
# ============================================================


def _safe_float(
    value: Any,
    default: float = 0.0,
) -> float:

    try:
        if value is None:
            return default

        result = float(value)

        if not np.isfinite(result):
            return default

        return result

    except (TypeError, ValueError):
        return default


def _safe_int(
    value: Any,
    default: int = 0,
) -> int:

    try:
        return int(float(value))

    except (TypeError, ValueError):
        return default


def _clamp(
    value: float,
    minimum: float,
    maximum: float,
) -> float:

    return max(
        minimum,
        min(maximum, value),
    )


def _normalize_text(value: Any) -> str:

    if value is None:
        return ""

    return " ".join(
        str(value)
        .strip()
        .lower()
        .split()
    )


# ============================================================
# MODEL DIRECTORY
# ============================================================


def _select_model_directory(
    mode: str = "auto",
) -> tuple[str, str]:

    """
    Returns:
        (directory, source)

    auto:
        use real models only if actual trained artifacts exist.
        otherwise use demo models.
    """

    mode = _normalize_text(mode)

    if mode not in {"auto", "real", "demo"}:
        raise ValueError(
            "mode must be one of: auto, real, demo"
        )

    required_models = [
        "linear_regression.joblib",
        "logistic_regression.joblib",
        "knn.joblib",
        "decision_tree.joblib",
        "random_forest.joblib",
        "kmeans.joblib",
    ]

    def has_all_models(directory: str) -> bool:

        return all(
            os.path.exists(
                os.path.join(directory, filename)
            )
            for filename in required_models
        )

    if mode == "real":

        if has_all_models(REAL_MODEL_DIR):
            return REAL_MODEL_DIR, "real"

        return REAL_MODEL_DIR, "real_unavailable"

    if mode == "demo":
        return DEMO_MODEL_DIR, "synthetic_demo"

    # auto

    if has_all_models(REAL_MODEL_DIR):
        return REAL_MODEL_DIR, "real"

    return DEMO_MODEL_DIR, "synthetic_demo"


# ============================================================
# MODEL LOADING
# ============================================================


@lru_cache(maxsize=20)
def _load_model_artifact(
    model_path: str,
) -> Any:

    if not os.path.exists(model_path):

        raise FileNotFoundError(
            f"Model artifact not found: {model_path}"
        )

    return joblib.load(model_path)


def _load_model(
    model_name: str,
    model_directory: str,
) -> Dict[str, Any]:

    path = os.path.join(
        model_directory,
        f"{model_name}.joblib",
    )

    return _load_model_artifact(path)


# ============================================================
# MODEL AVAILABILITY
# ============================================================


def _model_availability(
    model_directory: str,
) -> Dict[str, bool]:

    result = {}

    for model_name in MODEL_DISPLAY_NAMES:

        path = os.path.join(
            model_directory,
            f"{model_name}.joblib",
        )

        result[model_name] = os.path.exists(path)

    return result


# ============================================================
# STUDENT FEATURE HELPERS
# ============================================================


def _student_cluster_features(
    student: StudentProfile,
) -> Dict[str, float]:

    features = build_student_features(student)

    return {
        "cgpa": _safe_float(
            features.get("cgpa")
        ),

        "student_skill_count": _safe_float(
            features.get("student_skill_count")
        ),

        "verified_skill_count": _safe_float(
            features.get("verified_skill_count")
        ),

        "average_proficiency": _safe_float(
            features.get("average_proficiency")
        ),

        "project_count": _safe_float(
            features.get("project_count")
        ),

        "technology_count": _safe_float(
            features.get("technology_count")
        ),
    }


# ============================================================
# CLUSTER LABEL
# ============================================================


def _interpret_cluster(
    cluster_features: List[Dict[str, float]],
) -> str:

    if not cluster_features:
        return "General student group"

    avg_cgpa = np.mean([
        item["cgpa"]
        for item in cluster_features
    ])

    avg_proficiency = np.mean([
        item["average_proficiency"]
        for item in cluster_features
    ])

    avg_projects = np.mean([
        item["project_count"]
        for item in cluster_features
    ])

    avg_skills = np.mean([
        item["student_skill_count"]
        for item in cluster_features
    ])

    avg_tech = np.mean([
        item["technology_count"]
        for item in cluster_features
    ])

    if (
        avg_proficiency >= 3.5
        and avg_projects >= 2
        and avg_skills >= 6
    ):
        return "Placement Ready"

    if (
        avg_cgpa >= 7.5
        and avg_proficiency < 3
    ):
        return "Strong Academics / Skill Gap"

    if (
        avg_proficiency >= 3.5
        and avg_cgpa < 7.5
    ):
        return "Strong Skills / Theory Gap"

    if (
        avg_tech >= 5
        and avg_projects >= 2
    ):
        return "Project Oriented"

    return "Needs Development"


# ============================================================
# ANALYTICAL FALLBACK
# ============================================================


def _fallback_readiness(
    student_features: Dict[str, Any],
) -> float:

    cgpa = _safe_float(
        student_features.get("cgpa")
    )

    profile = _safe_float(
        student_features.get(
            "profile_completion"
        )
    )

    proficiency = _safe_float(
        student_features.get(
            "average_proficiency"
        )
    )

    projects = _safe_float(
        student_features.get(
            "project_count"
        )
    )

    skill_count = _safe_float(
        student_features.get(
            "student_skill_count"
        )
    )

    cgpa_score = _clamp(
        (cgpa / 10) * 100,
        0,
        100,
    )

    proficiency_score = _clamp(
        (proficiency / 5) * 100,
        0,
        100,
    )

    project_score = _clamp(
        (projects / 5) * 100,
        0,
        100,
    )

    skill_score = _clamp(
        (skill_count / 10) * 100,
        0,
        100,
    )

    readiness = (
        0.30 * cgpa_score
        + 0.25 * proficiency_score
        + 0.20 * profile
        + 0.15 * project_score
        + 0.10 * skill_score
    )

    return round(
        _clamp(readiness, 0, 100),
        2,
    )


# ============================================================
# OPPORTUNITY FEATURE BUILDING
# ============================================================


def _build_opportunity_dataframe(
    student: StudentProfile,
    opportunities: List[Opportunity],
) -> pd.DataFrame:

    from app.ml.feature_builder import (
        get_student_opportunity_features,
    )

    rows = []

    for opportunity in opportunities:

        try:

            features = get_student_opportunity_features(
                student,
                opportunity,
            )

            rows.append(features)

        except Exception:
            continue

    if not rows:
        return pd.DataFrame()

    return pd.DataFrame(rows)


# ============================================================
# MODEL PREDICTIONS
# ============================================================


def _predict_student_models(
    student: StudentProfile,
    opportunities: List[Opportunity],
    model_directory: str,
) -> Dict[str, Any]:

    result = {
        "linear_regression": None,
        "logistic_regression": None,
        "knn": None,
        "decision_tree": None,
        "random_forest": None,
    }

    dataframe = _build_opportunity_dataframe(
        student,
        opportunities,
    )

    if dataframe.empty:

        fallback = _fallback_readiness(
            build_student_features(student)
        )

        return {
            "linear_regression": fallback,
            "logistic_regression": fallback,
            "knn": fallback,
            "decision_tree": fallback,
            "random_forest": fallback,
        }

    # --------------------------------------------------------
    # LINEAR REGRESSION
    # --------------------------------------------------------

    try:

        artifact = _load_model(
            "linear_regression",
            model_directory,
        )

        model = artifact["model"]

        features = artifact.get(
            "features",
            CLASSIFICATION_FEATURES,
        )

        X = dataframe.reindex(
            columns=features,
        )

        predictions = model.predict(X)

        result["linear_regression"] = round(
            float(
                np.mean(predictions)
            ),
            2,
        )

    except Exception:

        result["linear_regression"] = None

    # --------------------------------------------------------
    # CLASSIFICATION MODELS
    # --------------------------------------------------------

    classifier_names = [
        "logistic_regression",
        "knn",
        "decision_tree",
        "random_forest",
    ]

    for model_name in classifier_names:

        try:

            artifact = _load_model(
                model_name,
                model_directory,
            )

            model = artifact["model"]

            features = artifact.get(
                "features",
                CLASSIFICATION_FEATURES,
            )

            X = dataframe.reindex(
                columns=features,
            )

            if hasattr(model, "predict_proba"):

                probabilities = model.predict_proba(X)

                if probabilities.shape[1] > 1:

                    prediction = (
                        np.mean(
                            probabilities[:, 1]
                        )
                        * 100
                    )

                else:

                    prediction = (
                        np.mean(
                            probabilities[:, 0]
                        )
                        * 100
                    )

            else:

                predictions = model.predict(X)

                prediction = (
                    np.mean(predictions)
                    * 100
                )

            result[model_name] = round(
                float(
                    _clamp(
                        prediction,
                        0,
                        100,
                    )
                ),
                2,
            )

        except Exception:

            result[model_name] = None

    return result


# ============================================================
# MODEL CONSENSUS
# ============================================================


def _calculate_consensus(
    predictions: Dict[str, Any],
    fallback: float,
) -> float:

    values = []

    for value in predictions.values():

        if value is not None:

            numeric = _safe_float(
                value,
                -1,
            )

            if numeric >= 0:
                values.append(numeric)

    if not values:

        return round(
            fallback,
            2,
        )

    return round(
        _clamp(
            float(np.mean(values)),
            0,
            100,
        ),
        2,
    )


# ============================================================
# READINESS BAND
# ============================================================


def _readiness_band(
    score: float,
) -> str:

    if score >= 80:
        return "Placement Ready"

    if score >= 65:
        return "Near Ready"

    if score >= 50:
        return "Trainable"

    return "Needs Intervention"


# ============================================================
# INTERVENTION BUILDER
# ============================================================


def _build_interventions(
    skill_gaps: List[Dict[str, Any]],
    clusters: List[Dict[str, Any]],
    readiness: float,
) -> List[Dict[str, Any]]:

    interventions = []

    # --------------------------------------------------------
    # TOP SKILL GAP
    # --------------------------------------------------------

    if skill_gaps:

        top_skill = skill_gaps[0]

        interventions.append({
            "title": f"Run a {top_skill['skill']} workshop",
            "priority": "high",
            "reason": (
                f"{top_skill['skill']} has high industry demand "
                f"but relatively low cohort readiness."
            ),
            "recommended_action": (
                f"Conduct a focused {top_skill['skill']} "
                "learning and practice workshop."
            ),
        })

    # --------------------------------------------------------
    # CLUSTER-BASED INTERVENTIONS
    # --------------------------------------------------------

    cluster_names = {
        item["cluster_name"]
        for item in clusters
    }

    if "Strong Academics / Skill Gap" in cluster_names:

        interventions.append({
            "title": "Increase coding-oriented practice",
            "priority": "high",
            "reason": (
                "A student group shows stronger academic "
                "performance than practical skill proficiency."
            ),
            "recommended_action": (
                "Use coding labs, DSA practice and mini-projects."
            ),
        })

    if "Strong Skills / Theory Gap" in cluster_names:

        interventions.append({
            "title": "Strengthen core theory",
            "priority": "medium",
            "reason": (
                "A student group has stronger practical skills "
                "but comparatively weaker academic indicators."
            ),
            "recommended_action": (
                "Run concept revision sessions and "
                "topic-level assessments."
            ),
        })

    # --------------------------------------------------------
    # LOW COHORT READINESS
    # --------------------------------------------------------

    if readiness < 50:

        interventions.append({
            "title": "Launch targeted intervention cohort",
            "priority": "critical",
            "reason": (
                "Overall cohort readiness is below the "
                "recommended placement-readiness threshold."
            ),
            "recommended_action": (
                "Create a structured learning, practice and "
                "reassessment cycle."
            ),
        })

    # --------------------------------------------------------
    # DEFAULT INTERVENTION
    # --------------------------------------------------------

    if not interventions:

        interventions.append({
            "title": "Continue placement preparation",
            "priority": "low",
            "reason": (
                "Current cohort indicators do not show a "
                "critical intervention requirement."
            ),
            "recommended_action": (
                "Continue assessments, projects and periodic "
                "readiness recalculation."
            ),
        })

    return interventions[:5]


# ============================================================
# PRIORITY SKILL GAPS
# ============================================================


def _build_skill_gaps(
    db: Session,
) -> List[Dict[str, Any]]:

    from app.services.analytics import (
        most_demanded_skills,
        student_skill_gap_summary,
    )

    demand = most_demanded_skills(
        db,
        limit=15,
    )

    gap = student_skill_gap_summary(
        db,
        limit=15,
    )

    demand_map = {
        item["label"]: item["value"]
        for item in demand
    }

    results = []

    for item in gap:

        skill = item["label"]

        demand_value = _safe_float(
            demand_map.get(
                skill,
                0,
            )
        )

        gap_value = _safe_float(
            item["value"]
        )

        priority = (
            gap_value * 0.6
            + demand_value * 0.4
        )

        results.append({
            "skill": skill,
            "skill_gap": round(
                gap_value,
                2,
            ),
            "industry_demand": round(
                demand_value,
                2,
            ),
            "priority_score": round(
                priority,
                2,
            ),
        })

    results.sort(
        key=lambda item: item["priority_score"],
        reverse=True,
    )

    return results[:10]


# ============================================================
# MAIN FACULTY AI FUNCTION
# ============================================================


def build_faculty_ai_insights(
    db: Session,
    mode: str = "auto",
) -> Dict[str, Any]:

    model_directory, prediction_source = (
        _select_model_directory(mode)
    )

    students_query = db.query(
        StudentProfile
    )

    # --------------------------------------------------------
    # FETCH FACULTY PROFILE
    # --------------------------------------------------------

    # We intentionally do not require a faculty profile here.
    # The router can provide department filtering later if
    # needed. Current endpoint gives department-level aggregate
    # analytics from the available student dataset.

    students = students_query.all()

    opportunities = (
        db.query(Opportunity)
        .filter(
            Opportunity.status == "active"
        )
        .all()
    )

    total_students = len(students)

    # --------------------------------------------------------
    # EMPTY DATA
    # --------------------------------------------------------

    if total_students == 0:

        return {
            "status": "ok",
            "prediction_source": prediction_source,
            "student_count": 0,
            "active_opportunity_count": len(
                opportunities
            ),
            "cohort_readiness": 0,
            "placement_ready_percentage": 0,
            "near_ready_percentage": 0,
            "trainable_percentage": 0,
            "intervention_needed_percentage": 0,
            "model_summary": {
                "models": list(
                    MODEL_DISPLAY_NAMES.values()
                ),
                "availability": _model_availability(
                    model_directory
                ),
            },
            "clusters": [],
            "priority_skill_gaps": _build_skill_gaps(
                db
            ),
            "interventions": [],
        }

    # --------------------------------------------------------
    # STUDENT-LEVEL ANALYSIS
    # --------------------------------------------------------

    student_results = []

    cluster_rows = []

    for student in students:

        features = build_student_features(
            student
        )

        fallback = _fallback_readiness(
            features
        )

        predictions = _predict_student_models(
            student,
            opportunities,
            model_directory,
        )

        consensus = _calculate_consensus(
            predictions,
            fallback,
        )

        student_results.append({
            "readiness": consensus,
            "band": _readiness_band(
                consensus
            ),
        })

        cluster_rows.append(
            _student_cluster_features(
                student
            )
        )

    # --------------------------------------------------------
    # COHORT READINESS
    # --------------------------------------------------------

    cohort_readiness = round(
        float(
            np.mean([
                item["readiness"]
                for item in student_results
            ])
        ),
        2,
    )

    placement_ready = sum(
        item["band"] == "Placement Ready"
        for item in student_results
    )

    near_ready = sum(
        item["band"] == "Near Ready"
        for item in student_results
    )

    trainable = sum(
        item["band"] == "Trainable"
        for item in student_results
    )

    intervention = sum(
        item["band"] == "Needs Intervention"
        for item in student_results
    )

    # --------------------------------------------------------
    # K-MEANS
    # --------------------------------------------------------

    clusters = []

    try:

        kmeans_artifact = _load_model(
            "kmeans",
            model_directory,
        )

        kmeans_model = kmeans_artifact[
            "model"
        ]

        kmeans_preprocessor = (
            kmeans_artifact.get(
                "preprocessor"
            )
        )

        cluster_dataframe = pd.DataFrame(
            cluster_rows
        )

        cluster_dataframe = (
            cluster_dataframe.reindex(
                columns=CLUSTER_FEATURES
            )
        )

        if kmeans_preprocessor is not None:

            transformed = (
                kmeans_preprocessor.transform(
                    cluster_dataframe
                )
            )

            cluster_labels = (
                kmeans_model.predict(
                    transformed
                )
            )

        else:

            cluster_labels = (
                kmeans_model.predict(
                    cluster_dataframe
                )
            )

        grouped = {}

        for index, label in enumerate(
            cluster_labels
        ):

            grouped.setdefault(
                int(label),
                [],
            ).append(
                cluster_rows[index]
            )

        for cluster_id, members in grouped.items():

            clusters.append({
                "cluster_id": cluster_id,
                "cluster_name": _interpret_cluster(
                    members
                ),
                "student_count": len(
                    members
                ),
                "percentage": round(
                    (
                        len(members)
                        / total_students
                    )
                    * 100,
                    2,
                ),
            })

    except Exception:

        clusters = []

    clusters.sort(
        key=lambda item: item["student_count"],
        reverse=True,
    )

    # --------------------------------------------------------
    # INTERVENTIONS
    # --------------------------------------------------------

    skill_gaps = _build_skill_gaps(
        db
    )

    interventions = _build_interventions(
        skill_gaps,
        clusters,
        cohort_readiness,
    )

    # --------------------------------------------------------
    # FINAL RESPONSE
    # --------------------------------------------------------

    return {
        "status": "ok",
        "prediction_source": prediction_source,
        "student_count": total_students,
        "active_opportunity_count": len(
            opportunities
        ),
        "cohort_readiness": cohort_readiness,
        "placement_ready_percentage": round(
            (
                placement_ready
                / total_students
            )
            * 100,
            2,
        ),
        "near_ready_percentage": round(
            (
                near_ready
                / total_students
            )
            * 100,
            2,
        ),
        "trainable_percentage": round(
            (
                trainable
                / total_students
            )
            * 100,
            2,
        ),
        "intervention_needed_percentage": round(
            (
                intervention
                / total_students
            )
            * 100,
            2,
        ),
        "model_summary": {
            "models": list(
                MODEL_DISPLAY_NAMES.values()
            ),
            "availability": _model_availability(
                model_directory
            ),
            "source": prediction_source,
        },
        "clusters": clusters,
        "priority_skill_gaps": skill_gaps,
        "interventions": interventions,
    }