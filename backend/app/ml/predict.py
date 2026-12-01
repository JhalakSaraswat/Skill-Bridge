from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Optional

import numpy as np
import pandas as pd

from app.ml.feature_builder import (
    get_student_opportunity_features,
)


# ============================================================
# SKILLBRIDGE ML PREDICTION ENGINE
# ============================================================
#
# This file is responsible for using the already-trained
# SkillBridge ML models for prediction.
#
# Six models:
#
# 1. Linear Regression
# 2. Logistic Regression
# 3. KNN
# 4. Decision Tree
# 5. Random Forest
# 6. K-Means
#
# IMPORTANT:
# ------------------------------------------------------------
# Training is handled by train_models.py.
# Feature creation is handled by feature_builder.py.
# This file ONLY loads trained artifacts and performs
# prediction/inference.
#
# Prediction flow:
#
# Student + Opportunity
#          ↓
# feature_builder.py
#          ↓
# feature DataFrame
#          ↓
# trained model artifact
#          ↓
# ML prediction
#          ↓
# explanation + skill analysis
#
# Real and synthetic/demo models are ALWAYS kept separate.
#
# ============================================================


# ============================================================
# PATHS
# ============================================================

ML_ROOT = Path(__file__).resolve().parent

MODEL_ROOT = ML_ROOT / "saved_models"

DEMO_MODEL_DIR = MODEL_ROOT / "demo"

REAL_MODEL_DIR = MODEL_ROOT / "real"

# Role-specific real model directories.
# The training pipeline stores each persona under its own folder.
REAL_STUDENT_MODEL_DIR = REAL_MODEL_DIR / "student"
REAL_COMPANY_MODEL_DIR = REAL_MODEL_DIR / "company"
REAL_FACULTY_MODEL_DIR = REAL_MODEL_DIR / "faculty"

PERSONA_MODEL_DIRS = {
    "student": REAL_STUDENT_MODEL_DIR,
    "company": REAL_COMPANY_MODEL_DIR,
    "faculty": REAL_FACULTY_MODEL_DIR,
}


# ============================================================
# MODEL NAMES
# ============================================================

CLASSIFIER_MODELS = (
    "logistic_regression",
    "knn",
    "decision_tree",
    "random_forest",
)

REGRESSION_MODEL = "linear_regression"

CLUSTER_MODEL = "kmeans"

ALL_MODELS = (
    "linear_regression",
    "logistic_regression",
    "knn",
    "decision_tree",
    "random_forest",
    "kmeans",
)


# ============================================================
# MODEL DISPLAY NAMES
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
# SAFE HELPERS
# ============================================================

def _safe_float(
    value: Any,
    default: float = 0.0,
) -> float:
    """
    Safely convert a value to float.

    Invalid values, None, NaN and infinity
    are converted to the supplied default.
    """

    try:

        if value is None:
            return default

        if isinstance(value, str):

            value = value.strip()

            if not value:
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
    """
    Safely convert a value to integer.
    """

    try:

        if value is None:
            return default

        return int(float(value))

    except (TypeError, ValueError):

        return default


def _normalize_text(
    value: Any,
) -> str:
    """
    Normalize text for reliable comparisons.
    """

    if value is None:
        return ""

    return " ".join(
        str(value)
        .strip()
        .lower()
        .split()
    )


def _clamp(
    value: float,
    minimum: float,
    maximum: float,
) -> float:
    """
    Keep a numeric value inside a specified range.
    """

    return max(
        minimum,
        min(maximum, value),
    )


# ============================================================
# MODEL AVAILABILITY
# ============================================================

def _model_artifact_exists(
    model_directory: Path,
    model_name: str,
) -> bool:
    """
    Check whether a specific trained model artifact exists.
    """

    return (
        model_directory
        / f"{model_name}.joblib"
    ).exists()


def _has_any_trained_models(
    model_directory: Path,
) -> bool:
    """
    Check whether the model directory contains at least
    one actual trained model artifact.

    This is intentionally different from simply checking
    whether the directory exists.

    This prevents auto mode from selecting an empty real/
    directory and incorrectly ignoring demo models.
    """

    if not model_directory.exists():
        return False

    return any(
        _model_artifact_exists(
            model_directory,
            model_name,
        )
        for model_name in ALL_MODELS
    )


# ============================================================
# MODEL DIRECTORY
# ============================================================

def _normalize_persona(persona: str) -> str:
    persona = _normalize_text(persona)
    if persona not in {"student", "company", "faculty"}:
        raise ValueError("persona must be one of: student, company, faculty")
    return persona


def _get_model_directory(
    mode: str,
    persona: str = "student",
) -> Path:
    """
    Select the model directory.

    Real models are stored separately:
        saved_models/real/student
        saved_models/real/company
        saved_models/real/faculty

    Demo models remain in:
        saved_models/demo
    """
    mode = _normalize_text(mode)
    persona = _normalize_persona(persona)

    if mode not in {"auto", "real", "demo"}:
        raise ValueError("mode must be one of: auto, real, demo")

    if mode == "demo":
        return DEMO_MODEL_DIR

    real_dir = PERSONA_MODEL_DIRS[persona]

    if mode == "real":
        return real_dir

    # auto: prefer the role-specific real model directory.
    if _has_any_trained_models(real_dir):
        return real_dir

    # Only student has the legacy demo recommendation path.
    if persona == "student" and _has_any_trained_models(DEMO_MODEL_DIR):
        return DEMO_MODEL_DIR

    # Return the role-specific directory so callers receive a
    # useful model-not-trained response instead of accidentally
    # using another persona's model.
    return real_dir

# ============================================================
# MODEL SOURCE
# ============================================================

def _is_synthetic_source(
    prediction_source: str,
) -> bool:
    """Return True when the prediction source is synthetic/demo data."""
    return _normalize_text(prediction_source) in {
        "synthetic_demo",
        "demo",
        "synthetic",
    }


def _get_prediction_source(
    model_directory: Path,
) -> str:
    """
    Return a stable source label for a model directory.
    """
    try:
        real_dirs = {
            path.resolve()
            for path in PERSONA_MODEL_DIRS.values()
        }
        if model_directory.resolve() in real_dirs:
            return "real"
    except Exception:
        pass

    return "synthetic_demo"

# ============================================================
# ARTIFACT LOADING
# ============================================================

@lru_cache(maxsize=20)
def _load_artifact_from_path(
    artifact_path: str,
) -> Any:
    """
    Load one joblib model artifact.

    The loaded artifact is cached in memory so repeated
    predictions do not repeatedly read the same .joblib file.
    """

    import joblib

    path = Path(
        artifact_path
    )

    if not path.exists():

        raise FileNotFoundError(
            f"Model artifact not found: {path}"
        )

    return joblib.load(
        path
    )


def load_artifact(
    model_name: str,
    mode: str = "auto",
    persona: str = "student",
) -> Dict[str, Any]:
    """
    Load one trained model artifact.

    The returned dictionary is normalized so both:

        dictionary artifacts

    and:

        raw sklearn objects

    can be handled safely.
    """

    model_name = _normalize_text(
        model_name
    )

    if model_name not in ALL_MODELS:

        raise ValueError(
            f"Unknown model '{model_name}'. "
            f"Available models: "
            f"{', '.join(ALL_MODELS)}"
        )

    persona = _normalize_persona(persona)

    model_directory = _get_model_directory(
        mode,
        persona=persona,
    )

    # Training stores role-specific artifacts with the persona prefix
    # (for example: company_logistic_regression.joblib), while some
    # older/demo artifacts use the plain model name. Support both
    # formats so the prediction engine can load the REAL models.
    candidate_paths = [
        model_directory / f"{persona}_{model_name}.joblib",
        model_directory / f"{model_name}.joblib",
    ]

    artifact_path = next(
        (path for path in candidate_paths if path.exists()),
        candidate_paths[0],
    )

    if not artifact_path.exists():

        return {
            "available": False,
            "model_name": model_name,
            "model_display_name":
                MODEL_DISPLAY_NAMES.get(
                    model_name,
                    model_name,
                ),
            "mode": mode,
            "model_directory":
                str(model_directory),
            "artifact_path":
                str(artifact_path),
            "error":
                (
                    "Model artifact not found: "
                    f"{artifact_path}"
                ),
        }

    try:

        artifact = (
            _load_artifact_from_path(
                str(artifact_path)
            )
        )

    except Exception as error:

        return {
            "available": False,
            "model_name": model_name,
            "model_display_name":
                MODEL_DISPLAY_NAMES.get(
                    model_name,
                    model_name,
                ),
            "mode": mode,
            "model_directory":
                str(model_directory),
            "artifact_path":
                str(artifact_path),
            "error":
                (
                    "Unable to load model: "
                    f"{error}"
                ),
        }

    # --------------------------------------------------------
    # Normalize artifact format.
    # --------------------------------------------------------

    if isinstance(
        artifact,
        dict,
    ):

        normalized = dict(
            artifact
        )

        normalized.setdefault(
            "model",
            None,
        )

        normalized.setdefault(
            "features",
            [],
        )

    else:

        normalized = {
            "model": artifact,
            "features": [],
        }

    prediction_source = (
        _get_prediction_source(
            model_directory
        )
    )

    normalized.update({

        "available": True,

        "model_name":
            model_name,

        "model_display_name":
            MODEL_DISPLAY_NAMES.get(
                model_name,
                model_name,
            ),

        "mode":
            mode,

        "persona":
            persona,

        "prediction_source":
            prediction_source,

        "is_synthetic_demo":
            _is_synthetic_source(
                prediction_source
            ),

        "artifact_path":
            str(artifact_path),

    })

    return normalized


# ============================================================
# LOAD ALL SIX MODELS
# ============================================================

def load_all_models(
    mode: str = "auto",
    persona: str = "student",
) -> Dict[str, Dict[str, Any]]:
    """
    Load all six SkillBridge ML models.

    Missing models are returned as unavailable instead of
    crashing the complete prediction process.
    """

    models = {}

    for model_name in ALL_MODELS:

        models[model_name] = (
            load_artifact(
                model_name,
                mode=mode,
                persona=persona,
            )
        )

    return models


# ============================================================
# FEATURE PREPARATION
# ============================================================

def _build_feature_dataframe(
    student: Any,
    opportunity: Any,
) -> pd.DataFrame:
    """
    Build one-row feature dataframe using the existing
    feature_builder.py implementation.

    IMPORTANT:
    We do not duplicate feature engineering here.

    feature_builder.py remains the single source of truth
    for student + opportunity features.
    """

    features = (
        get_student_opportunity_features(
            student,
            opportunity,
        )
    )

    if isinstance(
        features,
        pd.DataFrame,
    ):

        dataframe = (
            features.copy()
        )

    elif isinstance(
        features,
        dict,
    ):

        dataframe = pd.DataFrame(
            [features]
        )

    else:

        raise TypeError(
            "get_student_opportunity_features() "
            "must return a dict or pandas DataFrame."
        )

    if dataframe.empty:

        raise ValueError(
            "Feature builder returned "
            "an empty dataframe."
        )

    return dataframe


def prepare_input(
    features: pd.DataFrame,
    artifact: Dict[str, Any],
) -> pd.DataFrame:
    """
    Prepare input features according to the feature list
    saved with the trained model.

    This prevents feature-order mismatches between training
    and prediction.
    """

    if not isinstance(
        features,
        pd.DataFrame,
    ):

        features = pd.DataFrame(
            features
        )

    required_features = (
        artifact.get(
            "features",
            [],
        )
    )

    if required_features:

        required_features = list(
            required_features
        )

        prepared = pd.DataFrame(
            index=features.index
        )

        for feature_name in (
            required_features
        ):

            if (
                feature_name
                in features.columns
            ):

                prepared[
                    feature_name
                ] = features[
                    feature_name
                ]

            else:

                # Missing feature receives a safe default.
                prepared[
                    feature_name
                ] = 0

        return prepared

    return features.copy()


# ============================================================
# MODEL INPUT TRANSFORMATION
# ============================================================

def _transform_for_model(
    prepared_input: pd.DataFrame,
    artifact: Dict[str, Any],
) -> Any:
    """
    Apply a saved preprocessing transformer when one exists.

    This supports two artifact styles:

    1. Pipeline containing preprocessing + model

    2. Separate preprocessor + model
    """

    preprocessor = (
        artifact.get(
            "preprocessor"
        )
    )

    if preprocessor is not None:

        return preprocessor.transform(
            prepared_input
        )

    return prepared_input


def _get_model_object(
    artifact: Dict[str, Any],
) -> Any:
    """
    Extract the actual trained sklearn model.
    """

    model = (
        artifact.get(
            "model"
        )
    )

    if model is None:

        raise ValueError(
            "Model artifact does not contain "
            "a trained 'model' object."
        )

    return model


# ============================================================
# CLASSIFICATION
# ============================================================

def _predict_classifier(
    model_name: str,
    features: pd.DataFrame,
    artifact: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Run one classification model.

    Models supported:

        Logistic Regression
        KNN
        Decision Tree
        Random Forest
    """

    if not artifact.get(
        "available",
        False,
    ):

        return {

            "model":
                model_name,

            "model_name":
                artifact.get(
                    "model_display_name",
                    model_name,
                ),

            "status":
                "model_not_trained",

            "prediction":
                None,

            "prediction_value":
                None,

            "probability":
                None,

            "positive_probability":
                None,

            "error":
                artifact.get(
                    "error",
                    "Model unavailable.",
                ),

        }

    try:

        prepared = (
            prepare_input(
                features,
                artifact,
            )
        )

        model_input = (
            _transform_for_model(
                prepared,
                artifact,
            )
        )

        model = (
            _get_model_object(
                artifact
            )
        )

        prediction = (
            model.predict(
                model_input
            )
        )

        predicted_value = (
            _safe_int(
                prediction[0]
            )
        )

        positive_probability = None

        confidence = None

        # ----------------------------------------------------
        # Probability prediction
        # ----------------------------------------------------

        if hasattr(
            model,
            "predict_proba",
        ):

            probabilities = (
                model.predict_proba(
                    model_input
                )
            )

            if (
                probabilities is not None
                and len(probabilities) > 0
            ):

                probabilities_row = (
                    probabilities[0]
                )

                classes = getattr(
                    model,
                    "classes_",
                    None,
                )

                # --------------------------------------------
                # Correctly identify probability of class 1.
                #
                # This is different from np.max().
                # np.max() represents confidence in the
                # predicted class, not necessarily probability
                # of positive outcome.
                # --------------------------------------------

                if classes is not None:

                    positive_indices = [
                        index
                        for index, class_value
                        in enumerate(classes)
                        if _safe_int(
                            class_value,
                            -1,
                        ) == 1
                    ]

                    if positive_indices:

                        positive_probability = float(
                            probabilities_row[
                                positive_indices[0]
                            ]
                        )

                # Fallback for standard binary
                # [class 0, class 1] ordering.
                if (
                    positive_probability
                    is None
                    and len(
                        probabilities_row
                    ) >= 2
                ):

                    positive_probability = float(
                        probabilities_row[1]
                    )

                confidence = float(
                    np.max(
                        probabilities_row
                    )
                )

        # ----------------------------------------------------
        # Decision function fallback
        # ----------------------------------------------------

        elif hasattr(
            model,
            "decision_function",
        ):

            decision = (
                model.decision_function(
                    model_input
                )
            )

            if np.ndim(
                decision
            ) == 1:

                score = float(
                    decision[0]
                )

                positive_probability = (
                    1.0
                    /
                    (
                        1.0
                        +
                        np.exp(
                            -score
                        )
                    )
                )

                confidence = (
                    max(
                        positive_probability,
                        1.0
                        - positive_probability,
                    )
                )

        return {

            "model":
                model_name,

            "model_name":
                artifact.get(
                    "model_display_name",
                    model_name,
                ),

            "status":
                "predicted",

            "prediction":
                (
                    "positive"
                    if predicted_value == 1
                    else "negative"
                ),

            "prediction_value":
                predicted_value,

            "positive_probability":
                (
                    round(
                        positive_probability,
                        4,
                    )
                    if positive_probability
                    is not None
                    else None
                ),

            "confidence":
                (
                    round(
                        confidence,
                        4,
                    )
                    if confidence
                    is not None
                    else None
                ),

            "probability":
                (
                    round(
                        positive_probability,
                        4,
                    )
                    if positive_probability
                    is not None
                    else None
                ),

            "prediction_source":
                artifact.get(
                    "prediction_source"
                ),

            "is_synthetic_demo":
                artifact.get(
                    "is_synthetic_demo",
                    False,
                ),

        }

    except Exception as error:

        return {

            "model":
                model_name,

            "model_name":
                artifact.get(
                    "model_display_name",
                    model_name,
                ),

            "status":
                "prediction_error",

            "prediction":
                None,

            "prediction_value":
                None,

            "probability":
                None,

            "positive_probability":
                None,

            "confidence":
                None,

            "error":
                str(error),

        }


# ============================================================
# APPLICATION OUTCOME PREDICTION
# ============================================================

def predict_application_outcome(
    student: Any,
    opportunity: Any,
    mode: str = "auto",
) -> Dict[str, Any]:
    """
    Predict application outcome using the four
    classification models.

    Models:

        Logistic Regression
        KNN
        Decision Tree
        Random Forest

    A simple majority vote is calculated across
    successfully loaded models.
    """

    features = (
        _build_feature_dataframe(
            student,
            opportunity,
        )
    )

    results = {}

    successful_predictions = []

    for model_name in (
        CLASSIFIER_MODELS
    ):

        artifact = (
            load_artifact(
                model_name,
                mode=mode,
            )
        )

        result = (
            _predict_classifier(
                model_name,
                features,
                artifact,
            )
        )

        results[
            model_name
        ] = result

        if (
            result["status"]
            == "predicted"
        ):

            successful_predictions.append(
                result
            )

    # ========================================================
    # MAJORITY VOTE
    # ========================================================

    positive_votes = sum(
        1
        for result
        in successful_predictions
        if result.get(
            "prediction"
        ) == "positive"
    )

    negative_votes = sum(
        1
        for result
        in successful_predictions
        if result.get(
            "prediction"
        ) == "negative"
    )

    total_votes = (
        positive_votes
        + negative_votes
    )

    if total_votes == 0:

        consensus = (
            "insufficient_training_data"
        )

    elif (
        positive_votes
        > negative_votes
    ):

        consensus = "positive"

    elif (
        negative_votes
        > positive_votes
    ):

        consensus = "negative"

    else:

        consensus = "mixed"

    # ========================================================
    # PREDICTION SOURCE
    # ========================================================

    sources = [
        result.get(
            "prediction_source"
        )
        for result
        in successful_predictions
        if result.get(
            "prediction_source"
        )
    ]

    if sources:

        if all(
            source == "real"
            for source
            in sources
        ):

            prediction_source = "real"

        else:

            prediction_source = (
                "synthetic_demo"
            )

    else:

        prediction_source = None

    return {

        "status":
            (
                "predicted"
                if total_votes > 0
                else
                "insufficient_training_data"
            ),

        "overall_prediction":
            consensus,

        "vote_summary": {

            "positive":
                positive_votes,

            "negative":
                negative_votes,

            "total":
                total_votes,

        },

        "prediction_source":
            prediction_source,

        "is_synthetic_demo":
            (
                prediction_source
                == "synthetic_demo"
            ),

        "models":
            results,

    }


# ============================================================
# LINEAR REGRESSION
# ============================================================

def predict_match_score(
    student: Any,
    opportunity: Any,
    mode: str = "auto",
) -> Dict[str, Any]:
    """
    Predict an estimated match score using
    Linear Regression.

    The output is clamped to 0-100 because the
    SkillBridge match score is represented as a percentage.
    """

    features = (
        _build_feature_dataframe(
            student,
            opportunity,
        )
    )

    artifact = (
        load_artifact(
            REGRESSION_MODEL,
            mode=mode,
        )
    )

    if not artifact.get(
        "available",
        False,
    ):

        return {

            "status":
                "model_not_trained",

            "score":
                None,

            "prediction_source":
                None,

            "is_synthetic_demo":
                False,

            "error":
                artifact.get(
                    "error",
                    "Linear Regression "
                    "model unavailable.",
                ),

        }

    try:

        prepared = (
            prepare_input(
                features,
                artifact,
            )
        )

        model_input = (
            _transform_for_model(
                prepared,
                artifact,
            )
        )

        model = (
            _get_model_object(
                artifact
            )
        )

        prediction = (
            model.predict(
                model_input
            )
        )

        raw_score = (
            _safe_float(
                prediction[0]
            )
        )

        score = _clamp(
            raw_score,
            0.0,
            100.0,
        )

        return {

            "status":
                "predicted",

            "score":
                round(
                    score,
                    2,
                ),

            "raw_score":
                round(
                    raw_score,
                    2,
                ),

            "prediction_source":
                artifact.get(
                    "prediction_source"
                ),

            "is_synthetic_demo":
                artifact.get(
                    "is_synthetic_demo",
                    False,
                ),

        }

    except Exception as error:

        return {

            "status":
                "prediction_error",

            "score":
                None,

            "prediction_source":
                artifact.get(
                    "prediction_source"
                ),

            "is_synthetic_demo":
                artifact.get(
                    "is_synthetic_demo",
                    False,
                ),

            "error":
                str(error),

        }


# ============================================================
# K-MEANS STUDENT CLUSTER
# ============================================================

def predict_student_cluster(
    student: Any,
    opportunity: Any,
    mode: str = "auto",
) -> Dict[str, Any]:
    """
    Predict the student's K-Means cluster.

    K-Means training uses the student-level features
    saved in the artifact.

    The opportunity is accepted here for API consistency
    with the other prediction functions.
    """

    features = (
        _build_feature_dataframe(
            student,
            opportunity,
        )
    )

    artifact = (
        load_artifact(
            CLUSTER_MODEL,
            mode=mode,
        )
    )

    if not artifact.get(
        "available",
        False,
    ):

        return {

            "status":
                "model_not_trained",

            "cluster":
                None,

            "prediction_source":
                None,

            "is_synthetic_demo":
                False,

            "error":
                artifact.get(
                    "error",
                    "K-Means model unavailable.",
                ),

        }

    try:

        prepared = (
            prepare_input(
                features,
                artifact,
            )
        )

        model_input = (
            _transform_for_model(
                prepared,
                artifact,
            )
        )

        model = (
            _get_model_object(
                artifact
            )
        )

        prediction = (
            model.predict(
                model_input
            )
        )

        cluster = (
            _safe_int(
                prediction[0]
            )
        )

        return {

            "status":
                "predicted",

            "cluster":
                cluster,

            "prediction_source":
                artifact.get(
                    "prediction_source"
                ),

            "is_synthetic_demo":
                artifact.get(
                    "is_synthetic_demo",
                    False,
                ),

        }

    except Exception as error:

        return {

            "status":
                "prediction_error",

            "cluster":
                None,

            "prediction_source":
                artifact.get(
                    "prediction_source"
                ),

            "is_synthetic_demo":
                artifact.get(
                    "is_synthetic_demo",
                    False,
                ),

            "error":
                str(error),

        }


# ============================================================
# DETERMINISTIC SKILL ANALYSIS
# ============================================================

def _build_skill_analysis(
    student: Any,
    opportunity: Any,
) -> Dict[str, Any]:
    """
    Calculate deterministic skill matching.

    This is intentionally separate from ML.

    Why?

    ML prediction tells us what the trained model estimates.

    Skill analysis tells us WHY the profile matches or
    does not match the opportunity.

    Therefore both are returned to the frontend.
    """

    required_skills = []

    try:

        required_skills = list(
            opportunity.required_skills
        )

    except Exception:

        required_skills = []

    total_required = len(
        required_skills
    )

    matched_skills = []

    missing_skills = []

    mandatory_missing = []

    mandatory_total = 0

    # --------------------------------------------------------
    # Build student skill lookup.
    # --------------------------------------------------------

    student_skill_map = {}

    try:

        # IMPORTANT:
        # StudentProfile relationship is `skills`.
        # There is no `student_skills` relationship.
        student_skills = list(
            student.skills
        )

    except Exception:

        student_skills = []

    for student_skill in (
        student_skills
    ):

        skill = getattr(
            student_skill,
            "skill",
            None,
        )

        if skill is None:
            continue

        skill_name = getattr(
            skill,
            "name",
            None,
        )

        if not skill_name:
            continue

        normalized = (
            _normalize_text(
                skill_name
            )
        )

        student_skill_map[
            normalized
        ] = student_skill

    # --------------------------------------------------------
    # Compare opportunity requirements.
    # --------------------------------------------------------

    weighted_total = 0.0

    weighted_matched = 0.0

    for required in (
        required_skills
    ):

        skill = getattr(
            required,
            "skill",
            None,
        )

        if skill is None:
            continue

        skill_name = getattr(
            skill,
            "name",
            None,
        )

        if not skill_name:
            continue

        normalized_name = (
            _normalize_text(
                skill_name
            )
        )

        required_level = (
            _safe_float(
                getattr(
                    required,
                    "required_level",
                    1,
                ),
                1.0,
            )
        )

        importance_weight = (
            _safe_float(
                getattr(
                    required,
                    "importance_weight",
                    1,
                ),
                1.0,
            )
        )

        is_mandatory = bool(
            getattr(
                required,
                "is_mandatory",
                False,
            )
        )

        if is_mandatory:

            mandatory_total += 1

        student_skill = (
            student_skill_map.get(
                normalized_name
            )
        )

        student_level = 0.0

        if student_skill is not None:

            student_level = (
                _safe_float(
                    getattr(
                        student_skill,
                        "proficiency_level",
                        0,
                    ),
                    0.0,
                )
            )

        effective_required_level = max(
            required_level,
            1.0,
        )

        weighted_total += (
            importance_weight
            * effective_required_level
        )

        effective_match = min(
            student_level
            / effective_required_level,
            1.0,
        )

        weighted_matched += (
            importance_weight
            * effective_required_level
            * effective_match
        )

        if (
            student_level
            >= required_level
        ):

            matched_skills.append({

                "skill":
                    skill_name,

                "student_level":
                    round(
                        student_level,
                        2,
                    ),

                "required_level":
                    round(
                        required_level,
                        2,
                    ),

                "status":
                    "matched",

            })

        else:

            missing_item = {

                "skill":
                    skill_name,

                "student_level":
                    round(
                        student_level,
                        2,
                    ),

                "required_level":
                    round(
                        required_level,
                        2,
                    ),

                "gap":
                    round(
                        max(
                            required_level
                            - student_level,
                            0,
                        ),
                        2,
                    ),

                "is_mandatory":
                    is_mandatory,

            }

            missing_skills.append(
                missing_item
            )

            if is_mandatory:

                mandatory_missing.append(
                    missing_item
                )

    # ========================================================
    # COVERAGE CALCULATIONS
    # ========================================================

    if total_required > 0:

        skill_coverage = (
            len(matched_skills)
            /
            total_required
            *
            100
        )

    else:

        skill_coverage = 100.0

    if mandatory_total > 0:

        mandatory_coverage = (
            (
                mandatory_total
                -
                len(mandatory_missing)
            )
            /
            mandatory_total
            *
            100
        )

    else:

        mandatory_coverage = 100.0

    if weighted_total > 0:

        weighted_skill_match = (
            weighted_matched
            /
            weighted_total
            *
            100
        )

    else:

        weighted_skill_match = 100.0

    return {

        "required_skill_count":
            total_required,

        "matched_skill_count":
            len(matched_skills),

        "missing_skill_count":
            len(missing_skills),

        "skill_coverage":
            round(
                skill_coverage,
                2,
            ),

        "mandatory_skill_count":
            mandatory_total,

        "mandatory_missing_count":
            len(
                mandatory_missing
            ),

        "mandatory_coverage":
            round(
                mandatory_coverage,
                2,
            ),

        "weighted_skill_match":
            round(
                weighted_skill_match,
                2,
            ),

        "matched_skills":
            matched_skills,

        "missing_skills":
            missing_skills,

        "mandatory_missing_skills":
            mandatory_missing,

    }


# ============================================================
# ASSESSMENT INTELLIGENCE
# ============================================================

def _build_assessment_analysis(
    student: Any,
    opportunity: Any,
) -> Dict[str, Any]:
    """
    Expose assessment-derived evidence already stored by the
    existing SkillBridge assessment engine.

    This does not create a second assessment system. It reads
    StudentSkill.assessment_score and compares that evidence
    with the opportunity's required skills.
    """

    try:
        student_skills = list(student.skills or [])
    except Exception:
        student_skills = []

    assessed = []
    score_by_skill = {}

    for student_skill in student_skills:
        skill = getattr(student_skill, "skill", None)
        score = getattr(student_skill, "assessment_score", None)
        if skill is None or score is None:
            continue

        score_value = _safe_float(score, 0.0)
        name = getattr(skill, "name", None)
        if not name:
            continue

        normalized = _normalize_text(name)
        score_by_skill[normalized] = score_value
        assessed.append({
            "skill": name,
            "assessment_score": round(score_value, 2),
            "status": (
                "weak" if score_value < 50
                else "developing" if score_value < 70
                else "strong"
            ),
        })

    scores = [item["assessment_score"] for item in assessed]

    weak_count = sum(score < 50 for score in scores)
    strong_count = sum(score >= 70 for score in scores)

    required_with_evidence = 0
    required_weak = []
    required_strong = []

    try:
        required_skills = list(opportunity.required_skills or [])
    except Exception:
        required_skills = []

    for requirement in required_skills:
        skill = getattr(requirement, "skill", None)
        if skill is None:
            continue

        skill_name = getattr(skill, "name", None)
        if not skill_name:
            continue

        normalized = _normalize_text(skill_name)
        if normalized not in score_by_skill:
            continue

        required_with_evidence += 1
        score = score_by_skill[normalized]

        if score < 50:
            required_weak.append({
                "skill": skill_name,
                "assessment_score": round(score, 2),
                "required_level": round(
                    _safe_float(getattr(requirement, "required_level", 1), 1.0), 2
                ),
            })
        elif score >= 70:
            required_strong.append({
                "skill": skill_name,
                "assessment_score": round(score, 2),
            })

    required_count = len([
        item for item in required_skills
        if getattr(item, "skill", None) is not None
    ])

    assessment_skill_match = (
        required_with_evidence / required_count * 100
        if required_count else 100.0
    )

    weighted_total = 0.0
    weighted_score = 0.0

    for requirement in required_skills:
        skill = getattr(requirement, "skill", None)
        if skill is None:
            continue
        normalized = _normalize_text(getattr(skill, "name", ""))
        if normalized not in score_by_skill:
            continue

        weight = max(1.0, _safe_float(getattr(requirement, "importance_weight", 1), 1.0))
        weighted_total += weight
        weighted_score += weight * score_by_skill[normalized]

    weighted_match = (
        weighted_score / weighted_total
        if weighted_total else 0.0
    )

    return {
        "status": "available" if assessed else "no_assessment_evidence",
        "has_evidence": bool(assessed),
        "scored_skill_count": len(assessed),
        "average_assessment_score": round(
            sum(scores) / len(scores), 2
        ) if scores else None,
        "weak_assessment_skill_count": weak_count,
        "strong_assessment_skill_count": strong_count,
        "required_skills_with_evidence": required_with_evidence,
        "required_skills_with_weak_evidence": len(required_weak),
        "assessment_skill_match": round(assessment_skill_match, 2),
        "assessment_weighted_skill_match": round(weighted_match, 2),
        "assessed_skills": assessed,
        "weak_required_skills": required_weak,
        "strong_required_skills": required_strong,
    }


# ============================================================
# HUMAN-READABLE EXPLANATION
# ============================================================

def _build_explanation(
    skill_analysis: Dict[str, Any],
    application_prediction: Dict[str, Any],
    match_prediction: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Convert raw prediction + skill information into
    human-readable recommendation information.
    """

    missing_skills = (
        skill_analysis.get(
            "missing_skills",
            [],
        )
    )

    matched_skills = (
        skill_analysis.get(
            "matched_skills",
            [],
        )
    )

    overall_prediction = (
        application_prediction.get(
            "overall_prediction"
        )
    )

    score = (
        match_prediction.get(
            "score"
        )
    )

    strengths = [
        item["skill"]
        for item
        in matched_skills
    ]

    gaps = [
        item["skill"]
        for item
        in missing_skills
    ]

    reasons = []

    if gaps:

        reasons.append(
            "Missing or below-required skills: "
            + ", ".join(
                gaps[:6]
            )
        )

    if strengths:

        reasons.append(
            "Current strengths include: "
            + ", ".join(
                strengths[:6]
            )
        )

    if (
        skill_analysis.get(
            "mandatory_missing_count",
            0,
        )
        > 0
    ):

        reasons.append(
            "One or more mandatory skills "
            "are currently below the required level."
        )

    if (
        overall_prediction
        == "positive"
    ):

        recommendation = (
            "This opportunity appears "
            "relatively aligned with the "
            "current profile."
        )

    elif (
        overall_prediction
        == "negative"
    ):

        recommendation = (
            "The student should close the "
            "largest skill gaps before treating "
            "this opportunity as a strong match."
        )

    elif (
        overall_prediction
        == "mixed"
    ):

        recommendation = (
            "The available prediction signals "
            "are mixed, so skill evidence should "
            "be considered before making a decision."
        )

    else:

        recommendation = (
            "There is not enough trained-model "
            "evidence to provide an outcome prediction."
        )

    return {

        "strengths":
            strengths[:8],

        "skill_gaps":
            gaps[:8],

        "reasons":
            reasons,

        "recommendation":
            recommendation,

        "estimated_match_score":
            score,

        "score_is_estimate":
            True,

    }


# ============================================================
# COMPLETE ML RECOMMENDATION
# ============================================================

def generate_ml_recommendation(
    student: Any,
    opportunity: Any,
    mode: str = "auto",
) -> Dict[str, Any]:
    """
    Generate the complete ML recommendation for
    one student + opportunity pair.

    Six models:

        1. Linear Regression
        2. Logistic Regression
        3. KNN
        4. Decision Tree
        5. Random Forest
        6. K-Means

    The response also includes deterministic skill analysis
    and human-readable explanations.
    """

    # --------------------------------------------------------
    # 1. Deterministic skill intelligence
    # --------------------------------------------------------

    skill_analysis = (
        _build_skill_analysis(
            student,
            opportunity,
        )
    )

    # --------------------------------------------------------
    # 2. Classification prediction
    # --------------------------------------------------------

    application_prediction = (
        predict_application_outcome(
            student,
            opportunity,
            mode=mode,
        )
    )

    # --------------------------------------------------------
    # 3. Match score prediction
    # --------------------------------------------------------

    match_prediction = (
        predict_match_score(
            student,
            opportunity,
            mode=mode,
        )
    )

    # --------------------------------------------------------
    # 4. Student cluster
    # --------------------------------------------------------

    cluster_prediction = (
        predict_student_cluster(
            student,
            opportunity,
            mode=mode,
        )
    )

    # --------------------------------------------------------
    # 5. Assessment intelligence
    # --------------------------------------------------------

    assessment_analysis = (
        _build_assessment_analysis(
            student,
            opportunity,
        )
    )

    # --------------------------------------------------------
    # 6. Human explanation
    # --------------------------------------------------------

    explanation = (
        _build_explanation(
            skill_analysis,
            application_prediction,
            match_prediction,
        )
    )

    # ========================================================
    # DETERMINE OVERALL PREDICTION SOURCE
    # ========================================================

    prediction_sources = []

    for result in (
        application_prediction.get(
            "models",
            {},
        ).values()
    ):

        source = result.get(
            "prediction_source"
        )

        if source:

            prediction_sources.append(
                source
            )

    for result in (
        match_prediction,
        cluster_prediction,
    ):

        source = result.get(
            "prediction_source"
        )

        if source:

            prediction_sources.append(
                source
            )

    if prediction_sources:

        if all(
            source == "real"
            for source
            in prediction_sources
        ):

            prediction_source = "real"

        else:

            prediction_source = (
                "synthetic_demo"
            )

    else:

        prediction_source = None

    is_synthetic_demo = (
        prediction_source
        == "synthetic_demo"
    )

    # ========================================================
    # WARNING
    # ========================================================

    if is_synthetic_demo:

        warning = (
            "This recommendation uses "
            "synthetic demo-trained ML models. "
            "It is for product demonstration "
            "only and must not be used for "
            "real hiring, rejection, or "
            "employment decisions."
        )

    elif (
        prediction_source
        == "real"
    ):

        warning = (
            "This recommendation uses "
            "models trained from available "
            "real labelled application outcomes. "
            "The score is an estimate and is "
            "not a guarantee of selection."
        )

    else:

        warning = (
            "No trained model is currently "
            "available for reliable prediction. "
            "Use skill matching and assessment "
            "evidence instead."
        )

    # ========================================================
    # OPPORTUNITY INFORMATION
    # ========================================================

    opportunity_id = getattr(
        opportunity,
        "id",
        None,
    )

    opportunity_title = getattr(
        opportunity,
        "title",
        None,
    )

    # ========================================================
    # FINAL RESPONSE
    # ========================================================

    return {

        "opportunity_id":
            opportunity_id,

        "opportunity_title":
            opportunity_title,

        "overall_prediction":
            application_prediction.get(
                "overall_prediction"
            ),

        "prediction_source":
            prediction_source,

        "is_synthetic_demo":
            is_synthetic_demo,

        # This flag makes it explicit that the
        # system should not be treated as an
        # automatic employment decision maker.
        "not_for_real_selection":
            True,

        # ----------------------------------------------------
        # Classification models
        # ----------------------------------------------------

        "classification":
            application_prediction.get(
                "models",
                {},
            ),

        "vote_summary":
            application_prediction.get(
                "vote_summary",
                {},
            ),

        # ----------------------------------------------------
        # Linear Regression
        # ----------------------------------------------------

        "match_score":
            match_prediction,

        # ----------------------------------------------------
        # K-Means
        # ----------------------------------------------------

        "student_cluster":
            cluster_prediction,

        # ----------------------------------------------------
        # Deterministic skill intelligence
        # ----------------------------------------------------

        "skill_analysis":
            skill_analysis,

        # ----------------------------------------------------
        # Assessment-derived intelligence
        # ----------------------------------------------------

        "assessment_analysis":
            assessment_analysis,

        # ----------------------------------------------------
        # Human-readable explanation
        # ----------------------------------------------------

        "explanation":
            explanation,

        # ----------------------------------------------------
        # Safety/data-source warning
        # ----------------------------------------------------

        "warning":
            warning,

        # ----------------------------------------------------
        # Models used
        # ----------------------------------------------------

        "models_used": [
            MODEL_DISPLAY_NAMES[
                name
            ]
            for name
            in ALL_MODELS
        ],

    }


# ============================================================
# FAST OPPORTUNITY RANKING
# ============================================================

def rank_opportunities_by_skill_fit(
    student: Any,
    opportunities: list[Any],
) -> list[Dict[str, Any]]:
    """
    Fast first-stage opportunity ranking.

    IMPORTANT:

    This function does NOT load the six ML models.

    This is intentional.

    Suppose a student has 100 opportunities.

    Running six ML models against all 100 opportunities
    immediately is unnecessarily expensive.

    Instead:

        100 opportunities
              ↓
        deterministic skill ranking
              ↓
        top relevant opportunities
              ↓
        six-model ML prediction
              ↓
        final recommendation

    This makes the recommendation engine more efficient.
    """

    ranked = []

    for opportunity in opportunities:

        try:

            skill_analysis = (
                _build_skill_analysis(
                    student,
                    opportunity,
                )
            )

            # ------------------------------------------------
            # Fast deterministic score:
            #
            # 50% weighted skill match
            # 30% mandatory coverage
            # 20% overall skill coverage
            #
            # ------------------------------------------------

            fast_score = (

                (
                    skill_analysis[
                        "weighted_skill_match"
                    ]
                    * 0.50
                )

                +

                (
                    skill_analysis[
                        "mandatory_coverage"
                    ]
                    * 0.30
                )

                +

                (
                    skill_analysis[
                        "skill_coverage"
                    ]
                    * 0.20
                )

            )

            ranked.append({

                "opportunity_id":
                    getattr(
                        opportunity,
                        "id",
                        None,
                    ),

                "opportunity_title":
                    getattr(
                        opportunity,
                        "title",
                        None,
                    ),

                "fast_match_score":
                    round(
                        fast_score,
                        2,
                    ),

                "skill_analysis":
                    skill_analysis,

                "opportunity":
                    opportunity,

            })

        except Exception as error:

            ranked.append({

                "opportunity_id":
                    getattr(
                        opportunity,
                        "id",
                        None,
                    ),

                "opportunity_title":
                    getattr(
                        opportunity,
                        "title",
                        None,
                    ),

                "fast_match_score":
                    0.0,

                "skill_analysis":
                    {},

                "opportunity":
                    opportunity,

                "error":
                    str(error),

            })

    # --------------------------------------------------------
    # Highest skill-fit opportunity first.
    # --------------------------------------------------------

    ranked.sort(
        key=lambda item:
            item[
                "fast_match_score"
            ],
        reverse=True,
    )

    return ranked

# ============================================================
# ROLE-SPECIFIC REAL DATASET PREDICTION
# ============================================================

def _coerce_feature_input(features: Any) -> pd.DataFrame:
    """
    Convert a dict/DataFrame/object mapping into a one-row DataFrame.
    """
    if isinstance(features, pd.DataFrame):
        if features.empty:
            raise ValueError("Prediction feature dataframe is empty.")
        return features.copy()

    if isinstance(features, dict):
        return pd.DataFrame([features])

    if hasattr(features, "__dict__"):
        values = {
            key: value
            for key, value in vars(features).items()
            if not key.startswith("_")
        }
        return pd.DataFrame([values])

    raise TypeError(
        "features must be a dict, pandas DataFrame, or object with attributes."
    )


def _prepare_role_features(
    features: pd.DataFrame,
    artifact: Dict[str, Any],
) -> pd.DataFrame:
    """
    Align prediction input exactly to the feature list stored in
    the trained role-specific artifact.

    Missing columns are filled with 0. Extra columns are ignored.
    """
    required = list(artifact.get("features") or [])

    if not required:
        return features.copy()

    result = pd.DataFrame(index=features.index)

    for name in required:
        if name in features.columns:
            result[name] = features[name]
        else:
            result[name] = 0

    return result


def _predict_role_model(
    model_name: str,
    features: Any,
    persona: str,
    mode: str = "auto",
) -> Dict[str, Any]:
    """
    Run one real role-specific classifier.
    """
    artifact = load_artifact(
        model_name,
        mode=mode,
        persona=persona,
    )

    if not artifact.get("available"):
        return {
            "status": "model_not_trained",
            "model": model_name,
            "persona": persona,
            "error": artifact.get("error"),
        }

    try:
        dataframe = _coerce_feature_input(features)
        prepared = _prepare_role_features(dataframe, artifact)
        model = _get_model_object(artifact)

        prediction = model.predict(prepared)
        value = prediction[0]

        probabilities = None
        positive_probability = None
        confidence = None

        if hasattr(model, "predict_proba"):
            probabilities = model.predict_proba(prepared)
            if probabilities is not None and len(probabilities):
                row = probabilities[0]
                classes = getattr(model, "classes_", None)

                if classes is not None:
                    for i, cls in enumerate(classes):
                        if str(cls).strip().lower() in {
                            "1", "true", "yes", "positive", "success",
                            "selected", "hired", "successful"
                        }:
                            positive_probability = float(row[i])
                            break

                if positive_probability is None and len(row) >= 2:
                    positive_probability = float(row[1])

                confidence = float(np.max(row))

        return {
            "status": "predicted",
            "model": model_name,
            "persona": persona,
            "prediction": value.item() if hasattr(value, "item") else value,
            "positive_probability": (
                round(positive_probability, 4)
                if positive_probability is not None
                else None
            ),
            "confidence": (
                round(confidence, 4)
                if confidence is not None
                else None
            ),
            "prediction_source": artifact.get("prediction_source"),
            "artifact_path": artifact.get("artifact_path"),
            "metadata": artifact.get("metadata", {}),
        }

    except Exception as error:
        return {
            "status": "prediction_error",
            "model": model_name,
            "persona": persona,
            "error": str(error),
        }


def predict_role_classification(
    features: Any,
    persona: str,
    mode: str = "auto",
) -> Dict[str, Any]:
    """
    Predict a role-specific classification target.

    Student   -> application_outcome
    Company   -> hiring_outcome
    Faculty   -> intervention_success
    """
    persona = _normalize_persona(persona)

    results = {}
    predictions = []

    for model_name in CLASSIFIER_MODELS:
        result = _predict_role_model(
            model_name,
            features,
            persona,
            mode=mode,
        )
        results[model_name] = result

        if result.get("status") == "predicted":
            predictions.append(result)

    positive = 0
    negative = 0

    for result in predictions:
        value = str(result.get("prediction")).strip().lower()

        if value in {
            "1", "true", "yes", "positive", "success",
            "selected", "hired", "successful"
        }:
            positive += 1
        elif value in {
            "0", "false", "no", "negative", "failure",
            "rejected", "not_selected", "unsuccessful"
        }:
            negative += 1

    if positive > negative:
        consensus = "positive"
    elif negative > positive:
        consensus = "negative"
    elif positive == negative and positive > 0:
        consensus = "mixed"
    else:
        consensus = "insufficient_training_data"

    return {
        "status": "predicted" if predictions else "model_not_trained",
        "persona": persona,
        "target": {
            "student": "application_outcome",
            "company": "hiring_outcome",
            "faculty": "intervention_success",
        }[persona],
        "overall_prediction": consensus,
        "vote_summary": {
            "positive": positive,
            "negative": negative,
            "total": len(predictions),
        },
        "prediction_source": (
            "real"
            if predictions and all(
                item.get("prediction_source") == "real"
                for item in predictions
            )
            else "synthetic_demo"
            if predictions
            else None
        ),
        "models": results,
    }


def predict_role_regression(
    features: Any,
    persona: str,
    mode: str = "auto",
) -> Dict[str, Any]:
    """
    Predict the role-specific regression target.

    Student   -> match_score
    Company   -> hiring_success_rate
    Faculty   -> average_student_improvement
    """
    persona = _normalize_persona(persona)

    target = {
        "student": "match_score",
        "company": "hiring_success_rate",
        "faculty": "average_student_improvement",
    }[persona]

    artifact = load_artifact(
        REGRESSION_MODEL,
        mode=mode,
        persona=persona,
    )

    if not artifact.get("available"):
        return {
            "status": "model_not_trained",
            "persona": persona,
            "target": target,
            "prediction": None,
            "error": artifact.get("error"),
        }

    try:
        dataframe = _coerce_feature_input(features)
        prepared = _prepare_role_features(dataframe, artifact)
        model = _get_model_object(artifact)

        raw = _safe_float(model.predict(prepared)[0])

        return {
            "status": "predicted",
            "persona": persona,
            "target": target,
            "prediction": round(raw, 4),
            "prediction_source": artifact.get("prediction_source"),
            "artifact_path": artifact.get("artifact_path"),
        }

    except Exception as error:
        return {
            "status": "prediction_error",
            "persona": persona,
            "target": target,
            "prediction": None,
            "error": str(error),
        }


def predict_role_cluster(
    features: Any,
    persona: str,
    mode: str = "auto",
) -> Dict[str, Any]:
    """
    Predict the K-Means segment for a student/company/faculty record.
    """
    persona = _normalize_persona(persona)

    artifact = load_artifact(
        CLUSTER_MODEL,
        mode=mode,
        persona=persona,
    )

    if not artifact.get("available"):
        return {
            "status": "model_not_trained",
            "persona": persona,
            "cluster": None,
            "error": artifact.get("error"),
        }

    try:
        dataframe = _coerce_feature_input(features)
        prepared = _prepare_role_features(dataframe, artifact)

        transformed = _transform_for_model(
            prepared,
            artifact,
        )

        model = _get_model_object(artifact)
        cluster = _safe_int(model.predict(transformed)[0])

        return {
            "status": "predicted",
            "persona": persona,
            "cluster": cluster,
            "prediction_source": artifact.get("prediction_source"),
            "artifact_path": artifact.get("artifact_path"),
        }

    except Exception as error:
        return {
            "status": "prediction_error",
            "persona": persona,
            "cluster": None,
            "error": str(error),
        }


def predict_company_hiring(
    company_features: Any,
    mode: str = "auto",
) -> Dict[str, Any]:
    """
    Convenience wrapper for the Company ML layer.
    """
    return {
        "classification": predict_role_classification(
            company_features,
            persona="company",
            mode=mode,
        ),
        "regression": predict_role_regression(
            company_features,
            persona="company",
            mode=mode,
        ),
        "cluster": predict_role_cluster(
            company_features,
            persona="company",
            mode=mode,
        ),
    }


def predict_faculty_intervention(
    faculty_features: Any,
    mode: str = "auto",
) -> Dict[str, Any]:
    """
    Convenience wrapper for the Faculty ML layer.
    """
    return {
        "classification": predict_role_classification(
            faculty_features,
            persona="faculty",
            mode=mode,
        ),
        "regression": predict_role_regression(
            faculty_features,
            persona="faculty",
            mode=mode,
        ),
        "cluster": predict_role_cluster(
            faculty_features,
            persona="faculty",
            mode=mode,
        ),
    }


def predict_student_real_dataset(
    student_features: Any,
    mode: str = "auto",
) -> Dict[str, Any]:
    """
    Convenience wrapper for the Student real-dataset ML layer.

    This operates on the feature schema used by the 4200-row
    PostgreSQL student dataset.
    """
    return {
        "classification": predict_role_classification(
            student_features,
            persona="student",
            mode=mode,
        ),
        "regression": predict_role_regression(
            student_features,
            persona="student",
            mode=mode,
        ),
        "cluster": predict_role_cluster(
            student_features,
            persona="student",
            mode=mode,
        ),
    }


# ============================================================
# CACHE MANAGEMENT
# ============================================================

def clear_model_cache() -> None:
    """
    Clear cached model artifacts.

    IMPORTANT:
    Call this after retraining and saving new .joblib files.

    Example flow:

        train_models.py
              ↓
        save new models
              ↓
        clear_model_cache()
              ↓
        next prediction loads new models
    """

    _load_artifact_from_path.cache_clear()


def get_model_cache_info():
    """
    Return model-cache statistics.

    Useful for debugging and performance monitoring.
    """

    return (
        _load_artifact_from_path.cache_info()
    )