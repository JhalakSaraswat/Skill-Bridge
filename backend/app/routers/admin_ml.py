from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_admin

from app.ml.train_models import (
    MODEL_DIR,
    DEMO_MODEL_DIR,
    REAL_MODEL_DIR,
    train_all_models,
)

from app.ml.predict import clear_model_cache


router = APIRouter(
    prefix="/api/v1/admin/ml",
    tags=["Admin ML"],
)


# ============================================================
# MODEL CONFIGURATION
# ============================================================

MODEL_NAMES = [
    "linear_regression",
    "logistic_regression",
    "knn",
    "decision_tree",
    "random_forest",
    "kmeans",
]


MODEL_DISPLAY_NAMES = {
    "linear_regression": "Linear Regression",
    "logistic_regression": "Logistic Regression",
    "knn": "KNN",
    "decision_tree": "Decision Tree",
    "random_forest": "Random Forest",
    "kmeans": "K-Means",
}


# ============================================================
# PATH HELPERS
# ============================================================

def _as_path(value: str | os.PathLike) -> Path:
    """
    Convert an existing string/path value into pathlib.Path.
    """

    return Path(value)


# ============================================================
# JSON HELPERS
# ============================================================

def _read_json_file(
    path: str | os.PathLike,
) -> dict[str, Any]:
    """
    Safely read a JSON file.

    Returns an empty dictionary when the file does not exist
    or cannot be parsed.
    """

    path = _as_path(path)

    if not path.exists():
        return {}

    try:
        with path.open(
            "r",
            encoding="utf-8",
        ) as file:
            data = json.load(file)

        return (
            data
            if isinstance(data, dict)
            else {}
        )

    except (
        OSError,
        json.JSONDecodeError,
        TypeError,
        ValueError,
    ):
        return {}


# ============================================================
# MODEL FILE STATUS
# ============================================================

def _model_file_status(
    directory: str | os.PathLike,
) -> dict[str, Any]:
    """
    Return availability information for all six ML models.
    """

    directory = _as_path(directory)

    result: dict[str, Any] = {}

    for model_name in MODEL_NAMES:

        model_path = (
            directory
            / f"{model_name}.joblib"
        )

        result[model_name] = {
            "name": MODEL_DISPLAY_NAMES[
                model_name
            ],

            "available": model_path.exists(),

            "file": model_path.name,

            "modified_at": (
                datetime.fromtimestamp(
                    model_path.stat().st_mtime,
                    tz=timezone.utc,
                ).isoformat()
                if model_path.exists()
                else None
            ),
        }

    return result


# ============================================================
# BUILD COMPLETE ML STATUS
# ============================================================

def _build_status() -> dict[str, Any]:
    """
    Build the complete admin ML status response.
    """

    model_root = _as_path(MODEL_DIR)

    demo_dir = _as_path(
        DEMO_MODEL_DIR
    )

    real_dir = _as_path(
        REAL_MODEL_DIR
    )

    # --------------------------------------------------------
    # Training reports
    # --------------------------------------------------------

    demo_report = _read_json_file(
        demo_dir / "model_metrics.json"
    )

    real_report = _read_json_file(
        real_dir / "model_metrics.json"
    )

    hybrid_report = _read_json_file(
        model_root
        / "hybrid_training_report.json"
    )

    # --------------------------------------------------------
    # Model availability
    # --------------------------------------------------------

    demo_models = _model_file_status(
        demo_dir
    )

    real_models = _model_file_status(
        real_dir
    )

    demo_available = sum(
        1
        for item in demo_models.values()
        if item["available"]
    )

    real_available = sum(
        1
        for item in real_models.values()
        if item["available"]
    )

    # --------------------------------------------------------
    # Real-data eligibility
    # --------------------------------------------------------

    real_eligibility = (
        real_report.get(
            "eligibility",
            {},
        )
    )

    return {
        "status": "ok",

        "models": {
            "total": len(MODEL_NAMES),

            "demo_available": (
                demo_available
            ),

            "real_available": (
                real_available
            ),

            "demo": demo_models,

            "real": real_models,
        },

        "real_data": {
            "total_records": (
                real_eligibility.get(
                    "total_records",
                    0,
                )
            ),

            "labelled_records": (
                real_eligibility.get(
                    "labelled_records",
                    0,
                )
            ),

            "unique_students": (
                real_eligibility.get(
                    "unique_students",
                    0,
                )
            ),

            "classification_ready": (
                real_eligibility.get(
                    "classification_ready",
                    False,
                )
            ),

            "regression_ready": (
                real_eligibility.get(
                    "regression_ready",
                    False,
                )
            ),

            "clustering_ready": (
                real_eligibility.get(
                    "clustering_ready",
                    False,
                )
            ),
        },

        "demo_training": demo_report,

        "real_training": real_report,

        "hybrid_training": hybrid_report,

        "model_directories": {
            "demo": str(demo_dir),
            "real": str(real_dir),
        },
    }


# ============================================================
# ADMIN ML STATUS
# ============================================================

@router.get("/status")
def get_admin_ml_status(
    _: Any = Depends(require_admin),
):
    """
    Admin-only ML system status.

    Returns:

    - six model availability
    - demo model availability
    - real model availability
    - real-data eligibility
    - latest training reports
    """

    return _build_status()


# ============================================================
# TRAINING REPORT
# ============================================================

@router.get("/report")
def get_training_report(
    _: Any = Depends(require_admin),
):
    """
    Return the latest hybrid ML training report.
    """

    report_path = (
        _as_path(MODEL_DIR)
        / "hybrid_training_report.json"
    )

    if not report_path.exists():

        return {
            "status": "not_available",

            "message": (
                "No hybrid ML training report "
                "exists yet."
            ),
        }

    report = _read_json_file(
        report_path
    )

    return {
        "status": "ok",
        "report": report,
    }


# ============================================================
# MODEL AVAILABILITY
# ============================================================

@router.get("/models")
def get_model_availability(
    _: Any = Depends(require_admin),
):
    """
    Lightweight model availability endpoint.
    """

    demo_models = _model_file_status(
        DEMO_MODEL_DIR
    )

    real_models = _model_file_status(
        REAL_MODEL_DIR
    )

    models = []

    for model_name in MODEL_NAMES:

        models.append({
            "key": model_name,

            "name": MODEL_DISPLAY_NAMES[
                model_name
            ],

            "demo_available": (
                demo_models[
                    model_name
                ]["available"]
            ),

            "real_available": (
                real_models[
                    model_name
                ]["available"]
            ),
        })

    return {
        "status": "ok",
        "models": models,
    }


# ============================================================
# MANUAL ML TRAINING
# ============================================================

@router.post("/train")
def train_models_now(
    db: Session = Depends(get_db),
    _: Any = Depends(require_admin),
):
    """
    Manually execute the hybrid ML training pipeline.

    Demo models are always trained.

    Real models are trained only when the real
    SkillBridge dataset satisfies the eligibility
    requirements.
    """

    try:

        result = train_all_models(
            db
        )

        # ----------------------------------------------------
        # Clear cached model artifacts.
        # ----------------------------------------------------

        clear_model_cache()

        return {
            "status": "completed",

            "message": (
                "Hybrid ML training completed successfully."
            ),

            "trained_at": (
                datetime.now(
                    timezone.utc
                ).isoformat()
            ),

            "result": result,
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=(
                "ML training failed: "
                f"{str(error)}"
            ),
        ) from error