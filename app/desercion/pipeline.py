"""Cleaning, feature encoding, prediction and local explanations."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import TargetEncoder

from . import schema
from .schema import (
    CATEGORICAL_MODEL_FEATURES,
    FEATURE_BY_MODEL,
    MARITAL_LABELS,
    MODEL_FEATURES,
    MODEL_INPUT_COLUMNS,
    MODEL_NAME_TO_KEY,
    NUMERIC_MODEL_FEATURES,
    OCCUPATION_LABELS,
    APPLICATION_LABELS,
    COURSE_LABELS,
    PARENT_QUALIFICATION_CODE_TO_LEVEL,
    PREVIOUS_QUALIFICATION_CODE_TO_LEVEL,
)

RAW_RENAME = (
    ("Curricular units 1st sem", "S1"),
    ("Curricular units 2nd sem", "S2"),
)

REQUIRED_RAW_COLUMNS = (
    "Marital status",
    "Application mode",
    "Application order",
    "Course",
    "Daytime/evening attendance",
    "Previous qualification",
    "Previous qualification (grade)",
    "Nacionality",
    "Mother's qualification",
    "Father's qualification",
    "Mother's occupation",
    "Father's occupation",
    "Admission grade",
    "Displaced",
    "Educational special needs",
    "Debtor",
    "Tuition fees up to date",
    "Gender",
    "Scholarship holder",
    "Age at enrollment",
    "International",
    "S1 (credited)",
    "S1 (enrolled)",
    "S1 (evaluations)",
    "S1 (approved)",
    "S1 (grade)",
    "S1 (without evaluations)",
    "S2 (credited)",
    "S2 (enrolled)",
    "S2 (evaluations)",
    "S2 (approved)",
    "S2 (grade)",
    "S2 (without evaluations)",
    "Unemployment rate",
    "Inflation rate",
    "GDP",
    "Target",
)


def load_raw_data(path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(path, sep=";", encoding="utf-8-sig")
    df.columns = df.columns.str.strip()
    for old, new in RAW_RENAME:
        df.columns = df.columns.str.replace(old, new, regex=False)
    missing = [c for c in REQUIRED_RAW_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Faltan columnas en el CSV: {missing}")
    return df


def _exclusion_reason(row: pd.Series) -> str:
    if row["S1 (enrolled)"] == 0:
        return "Sin unidades matriculadas en S1"
    if row["S2 (enrolled)"] == 0:
        return "Sin unidades matriculadas en S2"
    if any(pd.isna(row[col]) for col in MODEL_FEATURES):
        return "Datos de cualificación incompletos"
    return ""


def prepare_static_data(raw: pd.DataFrame) -> pd.DataFrame:
    """Map raw UCI values to the model schema while keeping every CSV row."""
    df = raw.copy()
    df["actual_target"] = (
        df["Target"].map(lambda x: 0 if x in ("Enrolled", "Graduate") else 1).astype(int)
    )
    df["in_scope"] = (df["S1 (enrolled)"] > 0) & (df["S2 (enrolled)"] > 0)
    df["csv_row"] = np.arange(2, len(df) + 2)

    category_maps = {
        "Marital status": MARITAL_LABELS,
        "Application mode": APPLICATION_LABELS,
        "Course": COURSE_LABELS,
        "Mother's occupation": OCCUPATION_LABELS,
        "Father's occupation": OCCUPATION_LABELS,
    }
    for col, mapping in category_maps.items():
        df[col] = df[col].map(mapping).astype("category")

    df["Previous qualification"] = df["Previous qualification"].map(
        PREVIOUS_QUALIFICATION_CODE_TO_LEVEL
    )
    df["Mother's qualification"] = df["Mother's qualification"].map(
        PARENT_QUALIFICATION_CODE_TO_LEVEL
    )
    df["Father's qualification"] = df["Father's qualification"].map(
        PARENT_QUALIFICATION_CODE_TO_LEVEL
    )

    for col in NUMERIC_MODEL_FEATURES:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    missing = df[list(MODEL_FEATURES)].isna().any(axis=1)
    df["in_model_cohort"] = df["in_scope"] & ~missing
    df["exclusion_reason"] = df.apply(_exclusion_reason, axis=1)
    return df


def align_categories(
    X_train: pd.DataFrame, X_test: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    X_train = X_train.copy()
    X_test = X_test.copy()
    for col in CATEGORICAL_MODEL_FEATURES:
        categories = pd.Index(X_train[col].cat.categories).union(
            pd.Index(X_test[col].cat.categories), sort=False
        )
        X_train[col] = pd.Categorical(X_train[col], categories=categories)
        X_test[col] = pd.Categorical(X_test[col], categories=categories)
    return X_train, X_test


@dataclass
class ModelingData:
    cohort: pd.DataFrame
    X_train: pd.DataFrame
    X_test: pd.DataFrame
    X_train_cat: pd.DataFrame
    X_test_cat: pd.DataFrame
    X_train_te: pd.DataFrame
    X_test_te: pd.DataFrame
    y_train: pd.Series
    y_test: pd.Series
    encoder: TargetEncoder


def build_modeling_data(prepared: pd.DataFrame) -> ModelingData:
    cohort = prepared.loc[prepared["in_model_cohort"]].copy()
    for col in CATEGORICAL_MODEL_FEATURES:
        cohort[col] = cohort[col].cat.remove_unused_categories()

    X = cohort[list(MODEL_FEATURES)].copy()
    y = cohort["actual_target"].astype(int)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )
    X_train_cat, X_test_cat = align_categories(X_train, X_test)

    encoder = TargetEncoder(cv=5, smooth="auto", random_state=42)
    te_train = encoder.fit_transform(X_train_cat[list(CATEGORICAL_MODEL_FEATURES)], y_train)
    te_test = encoder.transform(X_test_cat[list(CATEGORICAL_MODEL_FEATURES)])
    X_train_te = pd.concat(
        [
            pd.DataFrame(
                te_train,
                columns=[f"{c}_te" for c in CATEGORICAL_MODEL_FEATURES],
                index=X_train.index,
            ),
            X_train_cat.drop(columns=list(CATEGORICAL_MODEL_FEATURES)),
        ],
        axis=1,
    )[list(MODEL_INPUT_COLUMNS)]
    X_test_te = pd.concat(
        [
            pd.DataFrame(
                te_test,
                columns=[f"{c}_te" for c in CATEGORICAL_MODEL_FEATURES],
                index=X_test.index,
            ),
            X_test_cat.drop(columns=list(CATEGORICAL_MODEL_FEATURES)),
        ],
        axis=1,
    )[list(MODEL_INPUT_COLUMNS)]

    return ModelingData(
        cohort=cohort,
        X_train=X_train,
        X_test=X_test,
        X_train_cat=X_train_cat,
        X_test_cat=X_test_cat,
        X_train_te=X_train_te,
        X_test_te=X_test_te,
        y_train=y_train,
        y_test=y_test,
        encoder=encoder,
    )


def _categorical_frame(
    records: pd.DataFrame, encoder: TargetEncoder
) -> pd.DataFrame:
    data: dict[str, pd.Categorical] = {}
    for i, col in enumerate(CATEGORICAL_MODEL_FEATURES):
        categories = getattr(encoder, "categories_", None)
        levels = categories[i] if categories is not None else records[col].unique()
        values = records[col]
        if isinstance(values.dtype, pd.CategoricalDtype):
            values = values.astype(object)
        known = values.isin(levels) | values.isna()
        values = values.where(known, None)
        data[col] = pd.Categorical(values, categories=levels)
    return pd.DataFrame(data, index=records.index)


def build_encoded_frame(records: pd.DataFrame, encoder: TargetEncoder) -> pd.DataFrame:
    """Apply the fitted target encoder and return columns in model order."""
    cat_frame = _categorical_frame(records, encoder)
    encoded = encoder.transform(cat_frame)
    cat_part = pd.DataFrame(
        encoded,
        columns=[f"{c}_te" for c in CATEGORICAL_MODEL_FEATURES],
        index=records.index,
    )
    num_part = records[list(NUMERIC_MODEL_FEATURES)].apply(
        pd.to_numeric, errors="coerce"
    )
    return pd.concat([cat_part, num_part], axis=1)[list(MODEL_INPUT_COLUMNS)]


def predict_frame(
    records: pd.DataFrame, model: Any, encoder: TargetEncoder, threshold: float = 0.5
) -> pd.DataFrame:
    encoded = build_encoded_frame(records, encoder)
    prob = np.asarray(model.predict_proba(encoded)[:, 1], dtype=float)
    out = records.copy()
    out["dropout_prob"] = prob
    out["predicted_label"] = (prob >= threshold).astype(int)
    out["confidence"] = np.maximum(prob, 1.0 - prob)
    return out


def _number_or_nan(value: object) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    return float(np.nan)


def new_record_frame(values: dict[str, object]) -> pd.DataFrame:
    row: dict[str, object] = {}
    for feature in schema.FEATURES:
        value = values.get(feature.key, feature.default)
        if feature.kind == "category":
            row[feature.model_name] = None if value is None else str(value)
        else:
            row[feature.model_name] = _number_or_nan(value)
    return pd.DataFrame([row], columns=list(MODEL_FEATURES))


def predict_record(
    values: dict[str, object],
    model: Any,
    encoder: TargetEncoder,
    threshold: float = 0.5,
) -> dict[str, object]:
    frame = new_record_frame(values)
    prob = float(model.predict_proba(build_encoded_frame(frame, encoder))[0, 1])
    label = int(prob >= threshold)
    return {
        "dropout_prob": prob,
        "predicted_label": label,
        "confidence": max(prob, 1.0 - prob),
    }


def local_contributions(
    values: dict[str, object],
    model: Any,
    encoder: TargetEncoder,
    top_n: int = 10,
) -> list[dict[str, object]]:
    """Return the strongest log-odds contributions for one student record."""
    frame = new_record_frame(values)
    encoded = build_encoded_frame(frame, encoder)
    booster = model.get_booster()
    dmatrix = xgb.DMatrix(encoded, feature_names=list(encoded.columns), missing=np.nan)
    values_contrib = np.asarray(
        booster.predict(dmatrix, pred_contribs=True, validate_features=True)
    )[0]
    contributions = values_contrib[:-1]

    rows: list[dict[str, object]] = []
    for col, contribution in zip(MODEL_INPUT_COLUMNS, contributions, strict=True):
        base_name = col[:-3] if col.endswith("_te") else col
        feature = FEATURE_BY_MODEL[base_name]
        key = MODEL_NAME_TO_KEY[base_name]
        raw_value = values.get(key, feature.default)
        rows.append(
            {
                "key": key,
                "label": feature.short_label,
                "value": schema.short_value(key, raw_value),
                "contribution": float(contribution),
            }
        )
    rows.sort(
        key=lambda item: abs(item["contribution"])
        if isinstance(item["contribution"], float)
        else 0.0,
        reverse=True,
    )
    return rows[:top_n]


def values_from_record(record: dict[str, object]) -> dict[str, object]:
    """Extract the 28 model values from a SQL record keyed by DB column."""
    return {feature.key: record.get(feature.key) for feature in schema.FEATURES}