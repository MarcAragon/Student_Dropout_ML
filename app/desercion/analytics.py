"""Aggregations for the admin dashboard."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from . import schema
from .config import TARGET_LABELS

S1_BINS = [-0.1, 0.5, 2.5, 4.5, 6.5, 100.0]
S1_LABELS = ["0", "1–2", "3–4", "5–6", "7+"]
AGE_BINS = [0, 19, 21, 24, 29, 100]
AGE_LABELS = ["≤19", "20–21", "22–24", "25–29", "30+"]


def enrich(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["dropout_prob"] = pd.to_numeric(out["dropout_prob"], errors="coerce")
    out["confidence"] = pd.to_numeric(out["confidence"], errors="coerce")
    out["riesgo_pct"] = out["dropout_prob"] * 100
    out["confianza_pct"] = out["confidence"] * 100
    out["riesgo_alto"] = out["predicted_label"].astype(int) == 1
    out["etiqueta"] = out["predicted_label"].map(TARGET_LABELS)
    out["curso_corto"] = out["course"].map(lambda v: schema.COURSE_SHORT.get(str(v), str(v)))
    out["origen"] = out["source"].map(
        {"static": "Histórico CSV", "encuesta": "Encuesta web"}
    ).fillna(out["source"])
    out["real"] = out["actual_target"].map(
        {0: "Permanencia", 1: "Deserción"}
    )
    out["s1_tramo"] = pd.cut(
        pd.to_numeric(out["s1_approved"], errors="coerce"),
        bins=S1_BINS,
        labels=S1_LABELS,
        include_lowest=True,
    )
    out["edad_grupo"] = pd.cut(
        pd.to_numeric(out["age_at_enrollment"], errors="coerce"),
        bins=AGE_BINS,
        labels=AGE_LABELS,
        include_lowest=True,
    )
    out["created_at"] = pd.to_datetime(out["created_at"], errors="coerce", utc=True)
    out["fecha"] = out["created_at"].dt.strftime("%Y-%m-%d %H:%M")
    return out


def kpis(df: pd.DataFrame) -> dict[str, Any]:
    total = len(df)
    high = int(df["riesgo_alto"].sum()) if total else 0
    actual = df["actual_target"].dropna()
    live = int((df["source"] == "encuesta").sum())
    return {
        "total": total,
        "high_risk": high,
        "high_risk_pct": high / total * 100 if total else 0.0,
        "actual_rate": float(actual.mean() * 100) if len(actual) else None,
        "actual_n": int(len(actual)),
        "avg_risk": float(df["riesgo_pct"].mean()) if total else 0.0,
        "avg_confidence": float(df["confianza_pct"].mean()) if total else 0.0,
        "live": live,
        "last_update": pd.Timestamp.now(tz="UTC").strftime("%H:%M:%S"),
    }


def risk_distribution(df: pd.DataFrame) -> pd.DataFrame:
    bins = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100.01]
    labels = [
        "0–10%",
        "10–20%",
        "20–30%",
        "30–40%",
        "40–50%",
        "50–60%",
        "60–70%",
        "70–80%",
        "80–90%",
        "90–100%",
    ]
    cut = pd.cut(df["riesgo_pct"], bins=bins, labels=labels, include_lowest=True, right=False)
    counts = cut.value_counts(sort=False).reindex(labels, fill_value=0)
    return pd.DataFrame({"Tramo": labels, "Estudiantes": counts.to_numpy()})


def course_summary(df: pd.DataFrame, top_n: int = 10) -> tuple[pd.DataFrame, bool]:
    grouped = (
        df.groupby("curso_corto", dropna=True)
        .agg(
            n=("id", "size"),
            riesgo=("riesgo_pct", "mean"),
            real=("actual_target", "mean"),
        )
        .reset_index()
    )
    if grouped.empty:
        return pd.DataFrame(
            columns=["Curso", "Riesgo estimado", "Tasa real", "Estudiantes"]
        ), False
    grouped["has_actual"] = grouped["real"].notna()
    has_actual = bool(grouped["has_actual"].any())
    grouped = grouped.sort_values("riesgo", ascending=False).head(top_n)
    grouped = grouped.sort_values("riesgo", ascending=True)
    frame = pd.DataFrame(
        {
            "Curso": grouped["curso_corto"],
            "Riesgo estimado": grouped["riesgo"].round(1),
            "Tasa real": grouped["real"].mul(100).round(1) if has_actual else np.nan,
            "Estudiantes": grouped["n"].astype(int),
        }
    )
    return frame, has_actual


def conditions_summary(df: pd.DataFrame) -> pd.DataFrame:
    conditions = [
        ("Beca", "scholarship_holder"),
        ("Deuda pendiente", "debtor"),
        ("Matrícula al día", "tuition_fees_up_to_date"),
    ]
    rows: list[dict[str, Any]] = []
    for label, key in conditions:
        values = pd.to_numeric(df[key], errors="coerce")
        group = df.assign(_value=values).dropna(subset=["_value"])
        means = group.groupby("_value")["riesgo_pct"].mean()
        rows.append(
            {
                "Condición": label,
                "No": round(float(means.get(0.0, np.nan)), 1),
                "Sí": round(float(means.get(1.0, np.nan)), 1),
            }
        )
    return pd.DataFrame(rows)


def s1_summary(df: pd.DataFrame) -> tuple[pd.DataFrame, bool]:
    grouped = (
        df.dropna(subset=["s1_tramo"])
        .groupby("s1_tramo", observed=True)
        .agg(
            n=("id", "size"),
            riesgo=("riesgo_pct", "mean"),
            real=("actual_target", "mean"),
        )
        .reindex(S1_LABELS)
        .reset_index()
    )
    grouped.columns = ["Tramo", "n", "riesgo", "real"]
    has_actual = bool(grouped["real"].notna().any())
    frame = pd.DataFrame(
        {
            "Tramo": grouped["Tramo"].astype(str),
            "Riesgo estimado": grouped["riesgo"].round(1),
            "Tasa real": grouped["real"].mul(100).round(1) if has_actual else np.nan,
            "Estudiantes": grouped["n"].fillna(0).astype(int),
        }
    )
    return frame, has_actual


def age_summary(df: pd.DataFrame) -> tuple[pd.DataFrame, bool]:
    grouped = (
        df.dropna(subset=["edad_grupo"])
        .groupby("edad_grupo", observed=True)
        .agg(
            n=("id", "size"),
            riesgo=("riesgo_pct", "mean"),
            real=("actual_target", "mean"),
        )
        .reindex(AGE_LABELS)
        .reset_index()
    )
    grouped.columns = ["Tramo", "n", "riesgo", "real"]
    has_actual = bool(grouped["real"].notna().any())
    frame = pd.DataFrame(
        {
            "Tramo": grouped["Tramo"].astype(str),
            "Riesgo estimado": grouped["riesgo"].round(1),
            "Tasa real": grouped["real"].mul(100).round(1) if has_actual else np.nan,
            "Estudiantes": grouped["n"].fillna(0).astype(int),
        }
    )
    return frame, has_actual


def scatter_points(df: pd.DataFrame, limit: int = 5000) -> pd.DataFrame:
    sample = df.dropna(subset=["s1_approved", "dropout_prob"])
    if len(sample) > limit:
        sample = sample.sample(limit, random_state=42)
    frame = pd.DataFrame(
        {
            "Aprobadas S1": pd.to_numeric(sample["s1_approved"], errors="coerce").round(0),
            "Riesgo": sample["riesgo_pct"].round(1),
        }
    )
    return frame.dropna()


def actual_vs_predicted(df: pd.DataFrame) -> pd.DataFrame | None:
    subset = df.dropna(subset=["actual_target"])
    if subset.empty:
        return None
    labels = ["Permanencia", "Deserción"]
    matrix = pd.crosstab(
        subset["real"],
        subset["etiqueta"],
        rownames=["Real"],
        colnames=["Predicción"],
    ).reindex(index=labels, columns=["Permanencia probable", "Riesgo de deserción"], fill_value=0)
    rows: list[dict[str, Any]] = []
    for actual in labels:
        for predicted in ["Permanencia probable", "Riesgo de deserción"]:
            rows.append(
                {
                    "Real": actual,
                    "Predicción": "Permanencia" if predicted == "Permanencia probable" else "Deserción",
                    "Estudiantes": int(matrix.loc[actual, predicted]),
                }
            )
    return pd.DataFrame(rows)


def records_view(df: pd.DataFrame) -> pd.DataFrame:
    frame = pd.DataFrame(
        {
            "ID": df["id"].astype(int),
            "Origen": df["origen"],
            "Fecha": df["fecha"],
            "Curso": df["curso_corto"],
            "Edad": pd.to_numeric(df["age_at_enrollment"], errors="coerce"),
            "Aprobadas S1": pd.to_numeric(df["s1_approved"], errors="coerce"),
            "Riesgo %": df["riesgo_pct"].round(1),
            "Etiqueta": df["etiqueta"],
            "Confianza %": df["confianza_pct"].round(1),
            "Desenlace real": df["real"],
        }
    )
    return frame


def recent_activity(df: pd.DataFrame, limit: int = 6) -> pd.DataFrame:
    recent = df.loc[df["source"] == "encuesta"].sort_values("id", ascending=False).head(limit)
    return records_view(recent)