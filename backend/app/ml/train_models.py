import os
import json
import joblib
import numpy as np
import pandas as pd

from datetime import datetime, timezone

from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.cluster import KMeans

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    silhouette_score,
)

from app.ml.feature_builder import build_training_dataframe
from app.ml.demo_dataset import generate_demo_dataset
from app.ml.dataset_loader import load_all_ml_datasets


# ============================================================
# DIRECTORIES
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_DIR = os.path.join(BASE_DIR, "saved_models")

REAL_MODEL_DIR = os.path.join(
    MODEL_DIR,
    "real"
)

DEMO_MODEL_DIR = os.path.join(
    MODEL_DIR,
    "demo"
)

STUDENT_MODEL_DIR = os.path.join(
    REAL_MODEL_DIR,
    "student"
)

COMPANY_MODEL_DIR = os.path.join(
    REAL_MODEL_DIR,
    "company"
)

FACULTY_MODEL_DIR = os.path.join(
    REAL_MODEL_DIR,
    "faculty"
)

for directory in [
    MODEL_DIR,
    REAL_MODEL_DIR,
    DEMO_MODEL_DIR,
    STUDENT_MODEL_DIR,
    COMPANY_MODEL_DIR,
    FACULTY_MODEL_DIR,
]:
    os.makedirs(
        directory,
        exist_ok=True
    )


# ============================================================
# CONFIGURATION
# ============================================================

RANDOM_STATE = 42


# ============================================================
# GENERIC PREPROCESSOR
# ============================================================

def create_preprocessor(
    numeric_features,
    categorical_features
):

    numeric_pipeline = Pipeline([
        (
            "imputer",
            SimpleImputer(
                strategy="median"
            )
        ),
        (
            "scaler",
            StandardScaler()
        ),
    ])

    categorical_pipeline = Pipeline([
        (
            "imputer",
            SimpleImputer(
                strategy="most_frequent"
            )
        ),
        (
            "encoder",
            OneHotEncoder(
                handle_unknown="ignore"
            )
        ),
    ])

    transformers = []

    if numeric_features:

        transformers.append(
            (
                "numeric",
                numeric_pipeline,
                numeric_features
            )
        )

    if categorical_features:

        transformers.append(
            (
                "categorical",
                categorical_pipeline,
                categorical_features
            )
        )

    return ColumnTransformer(
        transformers=transformers
    )


def create_pipeline(
    estimator,
    numeric_features,
    categorical_features
):

    return Pipeline([
        (
            "preprocessor",
            create_preprocessor(
                numeric_features,
                categorical_features
            )
        ),
        (
            "model",
            estimator
        ),
    ])


# ============================================================
# SAVE MODEL
# ============================================================

def save_model(
    model,
    path,
    features,
    target,
    dataset_type,
    task
):

    artifact = {
        "model": model,
        "features": features,
        "target": target,
        "metadata": {
            "dataset_type": dataset_type,
            "task": task,
            "trained_at": datetime.now(
                timezone.utc
            ).isoformat(),
        }
    }

    joblib.dump(
        artifact,
        path
    )


# ============================================================
# SAVE JSON
# ============================================================

def save_json(
    data,
    path
):

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=4,
            allow_nan=False
        )


# ============================================================
# CLASSIFICATION
# ============================================================

def train_classification_models(
    df,
    target,
    numeric_features,
    categorical_features,
    output_dir,
    dataset_name
):

    results = {}

    if df is None or df.empty:

        return {
            "status": "skipped",
            "reason": "Dataset is empty."
        }

    if target not in df.columns:

        return {
            "status": "skipped",
            "reason": (
                f"Target column '{target}' "
                "does not exist."
            )
        }

    data = df.copy()

    data[target] = pd.to_numeric(
        data[target],
        errors="coerce"
    )

    data = data.dropna(
        subset=[target]
    )

    if len(data) < 20:

        return {
            "status": "skipped",
            "reason": (
                "Not enough labelled records."
            )
        }

    data[target] = (
        data[target]
        .astype(int)
    )

    if data[target].nunique() != 2:

        return {
            "status": "skipped",
            "reason": (
                "Classification requires exactly "
                "two target classes."
            )
        }

    features = (
        numeric_features
        + categorical_features
    )

    for feature in features:

        if feature not in data.columns:

            data[feature] = 0

    X = data[features]
    y = data[target]

    try:

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=0.20,
            random_state=RANDOM_STATE,
            stratify=y
        )

    except Exception as error:

        return {
            "status": "failed",
            "reason": (
                f"Train/test split failed: {error}"
            )
        }

    models = {

        "logistic_regression":
            LogisticRegression(
                max_iter=1500,
                class_weight="balanced",
                random_state=RANDOM_STATE
            ),

        "knn":
            KNeighborsClassifier(
                n_neighbors=min(
                    7,
                    len(X_train)
                )
            ),

        "decision_tree":
            DecisionTreeClassifier(
                max_depth=7,
                min_samples_leaf=5,
                class_weight="balanced",
                random_state=RANDOM_STATE
            ),

        "random_forest":
            RandomForestClassifier(
                n_estimators=200,
                max_depth=10,
                min_samples_leaf=3,
                class_weight="balanced",
                random_state=RANDOM_STATE,
                n_jobs=-1
            ),
    }

    for name, estimator in models.items():

        try:

            pipeline = create_pipeline(
                estimator,
                numeric_features,
                categorical_features
            )

            pipeline.fit(
                X_train,
                y_train
            )

            predictions = pipeline.predict(
                X_test
            )

            probabilities = pipeline.predict_proba(
                X_test
            )[:, 1]

            metrics = {

                "accuracy": round(
                    float(
                        accuracy_score(
                            y_test,
                            predictions
                        )
                    ),
                    4
                ),

                "precision": round(
                    float(
                        precision_score(
                            y_test,
                            predictions,
                            zero_division=0
                        )
                    ),
                    4
                ),

                "recall": round(
                    float(
                        recall_score(
                            y_test,
                            predictions,
                            zero_division=0
                        )
                    ),
                    4
                ),

                "f1_score": round(
                    float(
                        f1_score(
                            y_test,
                            predictions,
                            zero_division=0
                        )
                    ),
                    4
                ),
            }

            try:

                metrics["roc_auc"] = round(
                    float(
                        __import__(
                            "sklearn.metrics",
                            fromlist=[
                                "roc_auc_score"
                            ]
                        ).roc_auc_score(
                            y_test,
                            probabilities
                        )
                    ),
                    4
                )

            except Exception:

                metrics["roc_auc"] = None

            model_path = os.path.join(
                output_dir,
                f"{dataset_name}_{name}.joblib"
            )

            save_model(
                pipeline,
                model_path,
                features,
                target,
                dataset_name,
                "classification"
            )

            results[name] = {
                "status": "trained",
                "metrics": metrics,
                "training_records": len(
                    X_train
                ),
                "testing_records": len(
                    X_test
                )
            }

            print(
                f"[OK] {dataset_name} "
                f"{name} trained"
            )

        except Exception as error:

            results[name] = {
                "status": "failed",
                "reason": str(error)
            }

            print(
                f"[ERROR] {dataset_name} "
                f"{name}: {error}"
            )

    return {
        "status": "completed",
        "target": target,
        "total_records": len(data),
        "models": results
    }


# ============================================================
# REGRESSION
# ============================================================

def train_regression_model(
    df,
    target,
    numeric_features,
    categorical_features,
    output_dir,
    dataset_name
):

    if df is None or df.empty:

        return {
            "status": "skipped",
            "reason": "Dataset is empty."
        }

    if target not in df.columns:

        return {
            "status": "skipped",
            "reason": (
                f"Target column '{target}' "
                "does not exist."
            )
        }

    data = df.copy()

    data[target] = pd.to_numeric(
        data[target],
        errors="coerce"
    )

    data = data.dropna(
        subset=[target]
    )

    if len(data) < 20:

        return {
            "status": "skipped",
            "reason": (
                "Not enough regression records."
            )
        }

    features = (
        numeric_features
        + categorical_features
    )

    for feature in features:

        if feature not in data.columns:

            data[feature] = 0

    X = data[features]
    y = data[target]

    try:

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=0.20,
            random_state=RANDOM_STATE
        )

        pipeline = create_pipeline(
            LinearRegression(),
            numeric_features,
            categorical_features
        )

        pipeline.fit(
            X_train,
            y_train
        )

        predictions = pipeline.predict(
            X_test
        )

        mse = mean_squared_error(
            y_test,
            predictions
        )

        metrics = {

            "mae": round(
                float(
                    mean_absolute_error(
                        y_test,
                        predictions
                    )
                ),
                4
            ),

            "mse": round(
                float(mse),
                4
            ),

            "rmse": round(
                float(
                    np.sqrt(mse)
                ),
                4
            ),

            "r2": round(
                float(
                    r2_score(
                        y_test,
                        predictions
                    )
                ),
                4
            )
        }

        model_path = os.path.join(
            output_dir,
            f"{dataset_name}_linear_regression.joblib"
        )

        save_model(
            pipeline,
            model_path,
            features,
            target,
            dataset_name,
            "regression"
        )

        print(
            f"[OK] {dataset_name} "
            "linear regression trained"
        )

        return {
            "status": "trained",
            "target": target,
            "training_records": len(
                X_train
            ),
            "testing_records": len(
                X_test
            ),
            "metrics": metrics
        }

    except Exception as error:

        return {
            "status": "failed",
            "reason": str(error)
        }


# ============================================================
# K-MEANS
# ============================================================

def train_kmeans(
    df,
    numeric_features,
    output_dir,
    dataset_name
):

    if df is None or df.empty:

        return {
            "status": "skipped",
            "reason": "Dataset is empty."
        }

    features = [
        feature
        for feature in numeric_features
        if feature in df.columns
    ]

    if len(features) < 2:

        return {
            "status": "skipped",
            "reason": (
                "At least two numeric features "
                "are required."
            )
        }

    data = df[features].copy()

    data = data.replace(
        [np.inf, -np.inf],
        np.nan
    )

    data = data.dropna(
        how="all"
    )

    if len(data) < 10:

        return {
            "status": "skipped",
            "reason": (
                "Not enough records for clustering."
            )
        }

    imputer = SimpleImputer(
        strategy="median"
    )

    scaler = StandardScaler()

    try:

        X = imputer.fit_transform(
            data
        )

        X = scaler.fit_transform(
            X
        )

        best_model = None
        best_k = None
        best_score = -1

        scores = {}

        max_k = min(
            6,
            len(X) - 1
        )

        for k in range(
            2,
            max_k + 1
        ):

            model = KMeans(
                n_clusters=k,
                random_state=RANDOM_STATE,
                n_init=20
            )

            labels = model.fit_predict(
                X
            )

            score = silhouette_score(
                X,
                labels
            )

            scores[str(k)] = round(
                float(score),
                4
            )

            if score > best_score:

                best_score = score
                best_k = k
                best_model = model

        artifact = {

            "model": best_model,

            "imputer": imputer,

            "scaler": scaler,

            "features": features,

            "metadata": {

                "dataset_type":
                    dataset_name,

                "best_k":
                    best_k,

                "silhouette_score":
                    round(
                        float(
                            best_score
                        ),
                        4
                    ),

                "trained_at":
                    datetime.now(
                        timezone.utc
                    ).isoformat()
            }
        }

        model_path = os.path.join(
            output_dir,
            f"{dataset_name}_kmeans.joblib"
        )

        joblib.dump(
            artifact,
            model_path
        )

        print(
            f"[OK] {dataset_name} "
            f"KMeans trained "
            f"(best K={best_k})"
        )

        return {

            "status": "trained",

            "best_k": best_k,

            "silhouette_score":
                round(
                    float(
                        best_score
                    ),
                    4
                ),

            "scores": scores,

            "records": len(data)
        }

    except Exception as error:

        return {
            "status": "failed",
            "reason": str(error)
        }


# ============================================================
# STUDENT DATASET
# ============================================================

def train_student_dataset(
    df
):

    print(
        "\n"
        + "=" * 60
    )

    print(
        "TRAINING REAL STUDENT DATASET"
    )

    print(
        "=" * 60
    )

    numeric_features = [

        "year_of_study",

        "cgpa",

        "skill_count",

        "average_proficiency",

        "assessment_score",

        "project_count",

        "certification_count",

        "internship_count",

        "coding_activity_score",

        "learning_consistency_score",

        "required_skill_count",

        "skill_match_score",

        "industry_readiness_score",

        "match_score",
    ]

    categorical_features = [

        "department",

        "opportunity_type",
    ]

    classification_numeric = [
        feature
        for feature in numeric_features
        if feature != "match_score"
    ]

    classification = train_classification_models(
        df,
        "application_outcome",
        classification_numeric,
        categorical_features,
        STUDENT_MODEL_DIR,
        "student"
    )

    regression = train_regression_model(
        df,
        "match_score",
        classification_numeric,
        categorical_features,
        STUDENT_MODEL_DIR,
        "student"
    )

    clustering = train_kmeans(
        df,
        classification_numeric,
        STUDENT_MODEL_DIR,
        "student"
    )

    return {
        "dataset": "student",
        "records": len(df),
        "classification": classification,
        "regression": regression,
        "clustering": clustering
    }


# ============================================================
# COMPANY DATASET
# ============================================================

def train_company_dataset(
    df
):

    print(
        "\n"
        + "=" * 60
    )

    print(
        "TRAINING REAL COMPANY DATASET"
    )

    print(
        "=" * 60
    )

    numeric_features = [

        "years_in_operation",

        "active_openings",

        "average_hiring_experience",

        "average_stipend_k",

        "remote_work_ratio",

        "skill_diversity_index",

        "campus_hiring_count",

        "candidate_pool_size",

        "hiring_success_rate",
    ]

    categorical_features = [

        "industry",

        "company_size",
    ]

    classification = train_classification_models(
        df,
        "hiring_outcome",
        numeric_features,
        categorical_features,
        COMPANY_MODEL_DIR,
        "company"
    )

    regression = train_regression_model(
        df,
        "hiring_success_rate",
        numeric_features,
        categorical_features,
        COMPANY_MODEL_DIR,
        "company"
    )

    clustering = train_kmeans(
        df,
        numeric_features,
        COMPANY_MODEL_DIR,
        "company"
    )

    return {
        "dataset": "company",
        "records": len(df),
        "classification": classification,
        "regression": regression,
        "clustering": clustering
    }


# ============================================================
# FACULTY DATASET
# ============================================================

def train_faculty_dataset(
    df
):

    print(
        "\n"
        + "=" * 60
    )

    print(
        "TRAINING REAL FACULTY DATASET"
    )

    print(
        "=" * 60
    )

    numeric_features = [

        "experience_years",

        "students_mentored",

        "assessments_conducted",

        "industry_sessions",

        "curriculum_alignment_score",

        "student_engagement_score",

        "intervention_count",

        "average_student_improvement",

        "at_risk_students_supported",
    ]

    categorical_features = [

        "department",
    ]

    classification = train_classification_models(
        df,
        "intervention_success",
        numeric_features,
        categorical_features,
        FACULTY_MODEL_DIR,
        "faculty"
    )

    regression = train_regression_model(
        df,
        "average_student_improvement",
        numeric_features,
        categorical_features,
        FACULTY_MODEL_DIR,
        "faculty"
    )

    clustering = train_kmeans(
        df,
        numeric_features,
        FACULTY_MODEL_DIR,
        "faculty"
    )

    return {
        "dataset": "faculty",
        "records": len(df),
        "classification": classification,
        "regression": regression,
        "clustering": clustering
    }


# ============================================================
# EXISTING STUDENT APPLICATION MODEL
# ============================================================

def train_existing_skillbridge_student_models(
    db
):

    print(
        "\n"
        + "=" * 60
    )

    print(
        "TRAINING EXISTING SKILLBRIDGE STUDENT MODEL"
    )

    print(
        "=" * 60
    )

    try:

        real_df = build_training_dataframe(
            db
        )

        if (
            real_df is None
            or real_df.empty
        ):

            print(
                "Existing application data "
                "is currently empty."
            )

            return {
                "status": "not_ready",
                "reason": (
                    "No real application "
                    "records available."
                )
            }

        print(
            "Existing application records:",
            len(real_df)
        )

        return {
            "status": "available",
            "records": len(real_df)
        }

    except Exception as error:

        print(
            "Existing SkillBridge "
            f"student model skipped: {error}"
        )

        return {
            "status": "skipped",
            "reason": str(error)
        }


# ============================================================
# DEMO MODEL TRAINING
# ============================================================

def train_demo_models():

    print(
        "\n"
        + "=" * 60
    )

    print(
        "TRAINING SYNTHETIC DEMO MODELS"
    )

    print(
        "=" * 60
    )

    try:

        demo_df = generate_demo_dataset()

        print(
            "Demo records:",
            len(demo_df)
        )

        numeric_features = [

            "cgpa",

            "year_of_study",

            "student_skill_count",

            "average_proficiency",

            "project_count",

            "technology_count",

            "assessment_score",

            "skill_match_score",
        ]

        categorical_features = []

        if "outcome_label" not in demo_df.columns:

            return {
                "status": "skipped",
                "reason": (
                    "Demo dataset does not "
                    "contain outcome_label."
                )
            }

        result = train_classification_models(
            demo_df,
            "outcome_label",
            numeric_features,
            categorical_features,
            DEMO_MODEL_DIR,
            "demo"
        )

        return result

    except Exception as error:

        return {
            "status": "failed",
            "reason": str(error)
        }


# ============================================================
# MAIN TRAINING FUNCTION
# ============================================================

def train_all_models(
    db
):

    print(
        "\n"
        + "=" * 70
    )

    print(
        "SKILLBRIDGE REAL ML TRAINING PIPELINE"
    )

    print(
        "=" * 70
    )

    # --------------------------------------------------------
    # 1. Load the new PostgreSQL datasets
    # --------------------------------------------------------

    print(
        "\nLoading ML datasets from PostgreSQL..."
    )

    datasets = load_all_ml_datasets(
        db
    )

    student_df = datasets.get(
        "student",
        pd.DataFrame()
    )

    company_df = datasets.get(
        "company",
        pd.DataFrame()
    )

    faculty_df = datasets.get(
        "faculty",
        pd.DataFrame()
    )

    print(
        f"Student dataset: {len(student_df)} rows"
    )

    print(
        f"Company dataset: {len(company_df)} rows"
    )

    print(
        f"Faculty dataset: {len(faculty_df)} rows"
    )

    # --------------------------------------------------------
    # 2. Train student
    # --------------------------------------------------------

    student_result = train_student_dataset(
        student_df
    )

    # --------------------------------------------------------
    # 3. Train company
    # --------------------------------------------------------

    company_result = train_company_dataset(
        company_df
    )

    # --------------------------------------------------------
    # 4. Train faculty
    # --------------------------------------------------------

    faculty_result = train_faculty_dataset(
        faculty_df
    )

    # --------------------------------------------------------
    # 5. Existing SkillBridge application model
    # --------------------------------------------------------

    existing_student_result = (
        train_existing_skillbridge_student_models(
            db
        )
    )

    # --------------------------------------------------------
    # 6. Demo models
    # --------------------------------------------------------

    demo_result = train_demo_models()

    # --------------------------------------------------------
    # 7. Final report
    # --------------------------------------------------------

    result = {

        "status": "completed",

        "trained_at":
            datetime.now(
                timezone.utc
            ).isoformat(),

        "datasets": {

            "student": {
                "records":
                    len(student_df)
            },

            "company": {
                "records":
                    len(company_df)
            },

            "faculty": {
                "records":
                    len(faculty_df)
            }
        },

        "student_ml":
            student_result,

        "company_ml":
            company_result,

        "faculty_ml":
            faculty_result,

        "existing_skillbridge_student":
            existing_student_result,

        "demo_ml":
            demo_result,

        "model_directories": {

            "student":
                STUDENT_MODEL_DIR,

            "company":
                COMPANY_MODEL_DIR,

            "faculty":
                FACULTY_MODEL_DIR,

            "demo":
                DEMO_MODEL_DIR
        }
    }

    report_path = os.path.join(
        REAL_MODEL_DIR,
        "all_models_training_report.json"
    )

    save_json(
        result,
        report_path
    )

    print(
        "\n"
        + "=" * 70
    )

    print(
        "ALL ML TRAINING COMPLETED"
    )

    print(
        "=" * 70
    )

    print(
        f"Student models: {STUDENT_MODEL_DIR}"
    )

    print(
        f"Company models: {COMPANY_MODEL_DIR}"
    )

    print(
        f"Faculty models: {FACULTY_MODEL_DIR}"
    )

    print(
        f"Training report: {report_path}"
    )

    print(
        "=" * 70
    )

    return result


# ============================================================
# DIRECT EXECUTION
# ============================================================

if __name__ == "__main__":

    from app.core.database import SessionLocal

    db = SessionLocal()

    try:

        result = train_all_models(
            db
        )

        print(
            "\nFINAL TRAINING SUMMARY:"
        )

        print(
            json.dumps(
                result,
                indent=4
            )
        )

    except Exception as error:

        print(
            "\n"
            + "=" * 70
        )

        print(
            "ML TRAINING FAILED"
        )

        print(
            "=" * 70
        )

        print(
            str(error)
        )

        raise

    finally:

        db.close()