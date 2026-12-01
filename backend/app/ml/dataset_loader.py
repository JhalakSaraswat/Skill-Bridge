import pandas as pd
from sqlalchemy import text


def load_student_dataset(db):
    query = text("""
        SELECT *
        FROM ml_student_dataset_training
    """)

    result = db.execute(query)
    rows = result.mappings().all()

    if not rows:
        return pd.DataFrame()

    return pd.DataFrame(rows)


def load_company_dataset(db):
    query = text("""
        SELECT *
        FROM ml_company_dataset_training
    """)

    result = db.execute(query)
    rows = result.mappings().all()

    if not rows:
        return pd.DataFrame()

    return pd.DataFrame(rows)


def load_faculty_dataset(db):
    query = text("""
        SELECT *
        FROM ml_faculty_dataset_training
    """)

    result = db.execute(query)
    rows = result.mappings().all()

    if not rows:
        return pd.DataFrame()

    return pd.DataFrame(rows)


def load_all_ml_datasets(db):
    return {
        "student": load_student_dataset(db),
        "company": load_company_dataset(db),
        "faculty": load_faculty_dataset(db),
    }