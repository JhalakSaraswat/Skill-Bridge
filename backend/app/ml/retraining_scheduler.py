from __future__ import annotations

import asyncio
import logging
import os

from app.core.database import SessionLocal
from app.ml.auto_retrain import maybe_retrain_real_models


logger = logging.getLogger("skillbridge.ml.retraining")


# -------------------------------------------------------------------
# CONFIGURATION
# -------------------------------------------------------------------

# Enable/disable automatic ML retraining.
# Default = enabled.
ENABLE_ML_RETRAINING = os.getenv(
    "SKILLBRIDGE_ENABLE_ML_SCHEDULER",
    "true",
).lower() in {
    "1",
    "true",
    "yes",
    "on",
}


# Default: check every 30 minutes.
# Can be changed using:
# SKILLBRIDGE_ML_RETRAIN_INTERVAL_SECONDS
try:
    RETRAIN_INTERVAL_SECONDS = int(
        os.getenv(
            "SKILLBRIDGE_ML_RETRAIN_INTERVAL_SECONDS",
            str(30 * 60),
        )
    )
except ValueError:
    RETRAIN_INTERVAL_SECONDS = 30 * 60


_scheduler_task: asyncio.Task | None = None


# -------------------------------------------------------------------
# SINGLE RETRAINING CHECK
# -------------------------------------------------------------------

def _run_retraining_check() -> None:
    """
    Run one real-data ML retraining check.

    A fresh DB session is created for every check and always closed
    afterward.
    """

    db = SessionLocal()

    try:
        result = maybe_retrain_real_models(db)

        status = result.get("status")

        logger.info(
            "SkillBridge ML retraining check completed: %s",
            result,
        )

        if status == "trained":
            logger.info(
                "SkillBridge real ML models were successfully retrained."
            )

        elif status == "not_ready":
            logger.info(
                "SkillBridge real ML retraining skipped: "
                "real training data is not ready yet."
            )

        elif status == "skipped":
            logger.info(
                "SkillBridge real ML retraining skipped: "
                "training data has not changed."
            )

        elif status == "failed":
            logger.error(
                "SkillBridge real ML retraining failed: %s",
                result,
            )

    except Exception:
        logger.exception(
            "SkillBridge ML retraining check failed."
        )

    finally:
        db.close()


# -------------------------------------------------------------------
# BACKGROUND LOOP
# -------------------------------------------------------------------

async def _retraining_loop() -> None:
    """
    Background loop that periodically checks whether the real
    ML models need retraining.

    The actual database/training work is moved to a worker thread
    so the FastAPI event loop is not blocked.
    """

    logger.info(
        "SkillBridge ML retraining scheduler started. "
        "Interval=%s seconds",
        RETRAIN_INTERVAL_SECONDS,
    )

    while True:
        try:
            await asyncio.to_thread(
                _run_retraining_check
            )

        except asyncio.CancelledError:
            logger.info(
                "SkillBridge ML retraining scheduler cancelled."
            )
            raise

        except Exception:
            logger.exception(
                "Unexpected ML retraining loop error."
            )

        # Wait before the next check.
        await asyncio.sleep(
            RETRAIN_INTERVAL_SECONDS
        )


# -------------------------------------------------------------------
# START SCHEDULER
# -------------------------------------------------------------------

def start_retraining_scheduler() -> asyncio.Task | None:
    """
    Start the background ML retraining scheduler.

    Returns:
        asyncio.Task when enabled.
        None when disabled through environment configuration.
    """

    global _scheduler_task

    if not ENABLE_ML_RETRAINING:
        logger.info(
            "SkillBridge ML retraining scheduler is disabled."
        )
        return None

    # Prevent duplicate scheduler tasks inside the same process.
    if (
        _scheduler_task is not None
        and not _scheduler_task.done()
    ):
        logger.info(
            "SkillBridge ML retraining scheduler is already running."
        )
        return _scheduler_task

    _scheduler_task = asyncio.create_task(
        _retraining_loop(),
        name="skillbridge-real-ml-retraining",
    )

    logger.info(
        "SkillBridge ML retraining background task created."
    )

    return _scheduler_task


# -------------------------------------------------------------------
# STOP SCHEDULER
# -------------------------------------------------------------------

async def stop_retraining_scheduler() -> None:
    """
    Stop the background ML retraining scheduler gracefully.
    """

    global _scheduler_task

    if _scheduler_task is None:
        return

    logger.info(
        "Stopping SkillBridge ML retraining scheduler..."
    )

    _scheduler_task.cancel()

    try:
        await _scheduler_task

    except asyncio.CancelledError:
        pass

    finally:
        _scheduler_task = None

    logger.info(
        "SkillBridge ML retraining scheduler stopped."
    )