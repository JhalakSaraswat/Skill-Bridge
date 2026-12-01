from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

import pandas as pd

from app.ml.feature_builder import build_training_dataframe
from app.ml.train_models import (
    REAL_MODEL_DIR,
    check_real_data_eligibility,
    train_dataset,
)
from app.ml.predict import clear_model_cache

REAL_MODEL_DIR = Path(REAL_MODEL_DIR)

STATE_FILE = REAL_MODEL_DIR / "real_training_state.json"
LOCK_FILE = REAL_MODEL_DIR / ".retraining.lock"


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


# ============================================================
# SAFE DATA FINGERPRINT
# ============================================================

def _make_json_safe(value: Any) -> Any:
    """
    Convert pandas / NumPy / Python values into deterministic
    JSON-safe values.

    This is important because the real ML dataframe contains
    list-valued columns such as:

        skill_gaps
        assessment_skill_gaps

    Those values cannot safely be used directly by pandas
    sorting/hashing operations.
    """

    if value is None:
        return None

    # Handle pandas NaN / NA / NaT safely.
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass

    # Lists / tuples.
    if isinstance(value, (list, tuple)):
        return [
            _make_json_safe(item)
            for item in value
        ]

    # Dictionaries.
    if isinstance(value, dict):
        return {
            str(key): _make_json_safe(val)
            for key, val in sorted(
                value.items(),
                key=lambda item: str(item[0]),
            )
        }

    # Sets.
    if isinstance(value, set):
        safe_values = [
            _make_json_safe(item)
            for item in value
        ]

        return sorted(
            safe_values,
            key=lambda item: json.dumps(
                item,
                sort_keys=True,
                default=str,
            ),
        )

    # NumPy scalar values.
    if hasattr(value, "item"):
        try:
            return _make_json_safe(value.item())
        except (ValueError, TypeError):
            pass

    # Datetime-like values.
    if hasattr(value, "isoformat"):
        try:
            return value.isoformat()
        except (ValueError, TypeError):
            pass

    # Primitive values.
    if isinstance(
        value,
        (
            str,
            int,
            float,
            bool,
        ),
    ):
        return value

    # Final fallback.
    return str(value)


def _data_fingerprint(df: pd.DataFrame) -> str:
    """
    Create a stable fingerprint of the current real training data.

    IMPORTANT:
    Do not use pandas sort_values() directly on the dataframe
    because some columns contain Python lists.

    Instead:
        1. normalize every cell to JSON-safe data
        2. convert each row to canonical JSON
        3. sort the serialized rows
        4. hash the resulting payload
    """

    if df.empty:
        return "empty"

    normalized = df.copy()

    # Stable column order.
    normalized = normalized.reindex(
        sorted(
            [str(column) for column in normalized.columns]
        ),
        axis=1,
    )

    # Build deterministic JSON representation for every row.
    serialized_rows = []

    for _, row in normalized.iterrows():

        row_data = {
            str(column): _make_json_safe(
                row[column]
            )
            for column in normalized.columns
        }

        serialized = json.dumps(
            row_data,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            default=str,
        )

        serialized_rows.append(serialized)

    # Order-independent dataset fingerprint.
    serialized_rows.sort()

    payload = "\n".join(
        serialized_rows
    ).encode("utf-8")

    return hashlib.sha256(
        payload
    ).hexdigest()


# ============================================================
# TRAINING STATE
# ============================================================

def _load_state() -> Dict[str, Any]:

    if not STATE_FILE.exists():
        return {}

    try:

        with STATE_FILE.open(
            "r",
            encoding="utf-8",
        ) as file:

            value = json.load(file)

        return (
            value
            if isinstance(value, dict)
            else {}
        )

    except (
        OSError,
        json.JSONDecodeError,
    ):

        return {}


def _save_state(
    state: Dict[str, Any],
) -> None:

    REAL_MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    temp_path = STATE_FILE.with_suffix(
        ".tmp"
    )

    with temp_path.open(
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            state,
            file,
            indent=2,
            allow_nan=False,
        )

    os.replace(
        temp_path,
        STATE_FILE,
    )


# ============================================================
# RETRAINING LOCK
# ============================================================

def _acquire_lock() -> bool:

    REAL_MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    try:

        fd = os.open(
            LOCK_FILE,
            os.O_CREAT
            | os.O_EXCL
            | os.O_WRONLY,
        )

        os.close(fd)

        return True

    except FileExistsError:

        return False


def _release_lock() -> None:

    try:

        LOCK_FILE.unlink()

    except FileNotFoundError:

        pass


# ============================================================
# REAL MODEL AUTO-RETRAINING
# ============================================================

def maybe_retrain_real_models(
    db,
    force: bool = False,
) -> Dict[str, Any]:
    """
    Check the real SkillBridge dataset and retrain the six
    real models only when all training thresholds are satisfied
    and the dataset has changed.

    This function is intended for:

        - Admin-triggered training
        - Scheduled background retraining
        - Future production workers

    It should NOT be called inside every prediction request.
    """

    if not _acquire_lock():

        return {
            "status": "already_running",
            "message": (
                "Real-model retraining is already running."
            ),
        }

    try:

        # ====================================================
        # 1. BUILD REAL TRAINING DATASET
        # ====================================================

        real_df = build_training_dataframe(
            db
        )

        # ====================================================
        # 2. CHECK DATA ELIGIBILITY
        # ====================================================

        eligibility = check_real_data_eligibility(
            real_df
        )

        # ====================================================
        # 3. CREATE DATASET FINGERPRINT
        # ====================================================

        fingerprint = _data_fingerprint(
            real_df
        )

        # ====================================================
        # 4. LOAD PREVIOUS TRAINING STATE
        # ====================================================

        state = _load_state()

        unique_students = (
            int(
                real_df[
                    "student_id"
                ].nunique()
            )
            if (
                not real_df.empty
                and "student_id"
                in real_df.columns
            )
            else 0
        )

        # ====================================================
        # 5. BUILD RESULT
        # ====================================================

        result: Dict[str, Any] = {

            "status": "checked",

            "checked_at": _utc_now(),

            "dataset": {

                "total_records": int(
                    len(real_df)
                ),

                "unique_students": (
                    unique_students
                ),

                "fingerprint": (
                    fingerprint
                ),
            },

            "eligibility": eligibility,
        }

        # ====================================================
        # 6. CHECK WHETHER ALL SIX MODELS CAN BE TRAINED
        # ====================================================

        all_ready = all(
            (
                eligibility[
                    "classification_ready"
                ],

                eligibility[
                    "regression_ready"
                ],

                eligibility[
                    "clustering_ready"
                ],
            )
        )

        if not all_ready:

            result["status"] = "not_ready"

            result["message"] = (
                "Real dataset has not reached "
                "the required training thresholds. "
                "Synthetic demo models remain active."
            )

            return result

        # ====================================================
        # 7. CHECK WHETHER DATA HAS CHANGED
        # ====================================================

        if (
            not force
            and state.get(
                "dataset_fingerprint"
            ) == fingerprint
            and state.get(
                "status"
            ) == "trained"
        ):

            result["status"] = "unchanged"

            result["message"] = (
                "Real training data has not changed "
                "since the last successful training run."
            )

            return result

        # ====================================================
        # 8. TRAIN INTO TEMPORARY DIRECTORY
        # ====================================================

        # Existing real models are untouched unless
        # the complete new training succeeds.

        with tempfile.TemporaryDirectory(
            prefix="skillbridge_real_ml_",
            dir=REAL_MODEL_DIR.parent,
        ) as temp_dir:

            temp_output = (
                Path(temp_dir)
                / "real"
            )

            temp_output.mkdir(
                parents=True,
                exist_ok=True,
            )

            metrics = train_dataset(
                real_df,
                str(temp_output),
                "real",
            )

            # =================================================
            # 9. VERIFY ALL SIX MODELS
            # =================================================

            model_names = (
                "linear_regression",
                "logistic_regression",
                "knn",
                "decision_tree",
                "random_forest",
                "kmeans",
            )

            model_count = sum(
                1
                for model_name
                in model_names
                if (
                    metrics
                    .get(
                        "models",
                        {},
                    )
                    .get(
                        model_name,
                        {},
                    )
                    .get(
                        "status"
                    )
                    == "trained"
                )
            )

            if model_count != 6:

                result["status"] = "failed"

                result["message"] = (
                    "Real training did not produce "
                    "all six models. Existing real "
                    "artifacts were preserved."
                )

                result["metrics"] = metrics

                return result

            # =================================================
            # 10. BACKUP EXISTING REAL MODELS
            # =================================================

            backup_dir = (
                REAL_MODEL_DIR.with_name(
                    "real_backup"
                )
            )

            if backup_dir.exists():

                shutil.rmtree(
                    backup_dir
                )

            # =================================================
            # 11. SWAP IN NEW MODELS
            # =================================================

            if REAL_MODEL_DIR.exists():

                REAL_MODEL_DIR.rename(
                    backup_dir
                )

            try:

                temp_output.rename(
                    REAL_MODEL_DIR
                )

            except Exception:

                # Roll back if replacement failed.

                if REAL_MODEL_DIR.exists():

                    shutil.rmtree(
                        REAL_MODEL_DIR
                    )

                if backup_dir.exists():

                    backup_dir.rename(
                        REAL_MODEL_DIR
                    )

                raise

            # =================================================
            # 12. REMOVE BACKUP AFTER SUCCESS
            # =================================================

            if backup_dir.exists():

                shutil.rmtree(
                    backup_dir
                )

        # ====================================================
        # 13. SAVE TRAINING STATE
        # ====================================================

        state = {

            "status": "trained",

            "trained_at": _utc_now(),

            "dataset_fingerprint": (
                fingerprint
            ),

            "dataset_records": int(
                len(real_df)
            ),

            "unique_students": (
                unique_students
            ),

            "models_trained": 6,
        }

        _save_state(
            state
        )

        # ====================================================
        # 14. CLEAR PREDICTION MODEL CACHE
        # ====================================================

        # predict.py may have already loaded the old models.
        # Clear that cache so the next prediction loads
        # the newly trained real models.

        clear_model_cache()

        # ====================================================
        # 15. SUCCESS
        # ====================================================

        result["status"] = "trained"

        result["message"] = (
            "All six real SkillBridge ML models "
            "were retrained successfully."
        )

        result["metrics"] = metrics

        return result

    except Exception as exc:

        # Keep the scheduler alive even if one
        # retraining attempt fails.

        return {
            "status": "failed",

            "checked_at": _utc_now(),

            "error": str(exc),
        }

    finally:

        # Always release the lock, including
        # failed training and unexpected exceptions.

        _release_lock()