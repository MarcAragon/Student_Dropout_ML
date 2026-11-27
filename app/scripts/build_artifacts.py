"""Rebuild the inference encoder and the evaluation report from data + model."""

from __future__ import annotations

import hashlib
import json
import math
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import sklearn
import xgboost
from sklearn.base import clone
from sklearn.calibration import calibration_curve
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    log_loss,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import StratifiedKFold

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from desercion.config import (  # noqa: E402
    CSV_PATH,
    ENCODER_PATH,
    MODEL_PATH,
    REPORT_PATH,
)
from desercion.pipeline import (  # noqa: E402
    build_modeling_data,
    load_raw_data,
    predict_frame,
    prepare_static_data,
)
from desercion.schema import (  # noqa: E402
    CATEGORICAL_MODEL_FEATURES,
    MODEL_INPUT_COLUMNS,
    MODEL_NAME_TO_KEY,
)

SCORING = {
    "auc": roc_auc_score,
    "ap": average_precision_score,
    "recall": recall_score,
    "precision": precision_score,
    "f1": f1_score,
    "bal_acc": balanced_accuracy_score,
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def finite(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): finite(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [finite(v) for v in value]
    if isinstance(value, np.ndarray):
        return [finite(v) for v in value.tolist()]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating, float)):
        value = float(value)
        return value if math.isfinite(value) else None
    if isinstance(value, (np.bool_,)):
        return bool(value)
    return value


def metric_row(y_true: pd.Series, prob: np.ndarray, threshold: float = 0.5) -> dict[str, float]:
    pred = (prob >= threshold).astype(int)
    return {
        name: float(fn(y_true, pred if name not in {"auc", "ap"} else prob))
        for name, fn in SCORING.items()
    }


def mean_ci(values: list[float]) -> dict[str, float]:
    from scipy.stats import t as t_dist

    arr = np.asarray(values, dtype=float)
    mean = float(arr.mean())
    se = float(arr.std(ddof=1) / np.sqrt(len(arr)))
    critical = float(t_dist.ppf(0.975, df=len(arr) - 1))
    return {"mean": mean, "low": mean - critical * se, "high": mean + critical * se}


def bootstrap_ci(
    y_true: pd.Series, prob: np.ndarray, metric: str, n_boot: int = 1000, seed: int = 42
) -> dict[str, float]:
    rng = np.random.default_rng(seed)
    y = np.asarray(y_true)
    p = np.asarray(prob)
    values: list[float] = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(y), len(y))
        if len(np.unique(y[idx])) < 2:
            continue
        if metric == "auc":
            values.append(float(roc_auc_score(y[idx], p[idx])))
        elif metric == "ap":
            values.append(float(average_precision_score(y[idx], p[idx])))
        elif metric == "f1":
            values.append(float(f1_score(y[idx], (p[idx] >= 0.5).astype(int))))
    return {
        "low": float(np.percentile(values, 2.5)),
        "high": float(np.percentile(values, 97.5)),
    }


def main() -> None:
    raw = load_raw_data(CSV_PATH)
    prepared = prepare_static_data(raw)
    data = build_modeling_data(prepared)

    model = joblib.load(MODEL_PATH)
    if list(model.feature_names_in_) != list(MODEL_INPUT_COLUMNS):
        raise ValueError("El modelo no tiene el orden de variables esperado.")

    t0 = time.perf_counter()
    test_prob = np.asarray(model.predict_proba(data.X_test_te)[:, 1], dtype=float)
    inference_seconds = time.perf_counter() - t0

    test_metrics = metric_row(data.y_test, test_prob)
    expected = {"auc": 0.9177, "ap": 0.8762, "recall": 0.8259, "precision": 0.7876}
    for key, value in expected.items():
        if abs(test_metrics[key] - value) > 5e-4:
            raise AssertionError(
                f"Reproducción inconsistente en {key}: {test_metrics[key]:.4f} != {value:.4f}"
            )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    fold_rows: list[dict[str, float]] = []
    fit_times: list[float] = []
    for fold, (train_idx, valid_idx) in enumerate(cv.split(data.X_train_te, data.y_train), 1):
        fold_model = clone(model)
        started = time.perf_counter()
        fold_model.fit(data.X_train_te.iloc[train_idx], data.y_train.iloc[train_idx])
        fit_times.append(time.perf_counter() - started)
        prob = fold_model.predict_proba(data.X_train_te.iloc[valid_idx])[:, 1]
        row = metric_row(data.y_train.iloc[valid_idx], prob)
        row["fold"] = float(fold)
        fold_rows.append(row)

    cv_summary = {
        metric: mean_ci([row[metric] for row in fold_rows])
        for metric in SCORING
    }

    # Refit on the full training split to measure a realistic fit time.
    timing_model = clone(model)
    t0 = time.perf_counter()
    timing_model.fit(data.X_train_te, data.y_train)
    fit_seconds = time.perf_counter() - t0

    fpr, tpr, _ = roc_curve(data.y_test, test_prob)
    precision, recall, _ = precision_recall_curve(data.y_test, test_prob)
    order = np.argsort(recall)
    precision, recall = precision[order], recall[order]

    def thin(x: np.ndarray, y: np.ndarray, limit: int = 300) -> tuple[list[float], list[float]]:
        if len(x) <= limit:
            return x.tolist(), y.tolist()
        idx = np.linspace(0, len(x) - 1, limit).round().astype(int)
        return x[idx].tolist(), y[idx].tolist()

    roc_x, roc_y = thin(fpr, tpr)
    pr_x, pr_y = thin(recall, precision)

    cm = confusion_matrix(data.y_test, (test_prob >= 0.5).astype(int))
    cal_obs, cal_pred = calibration_curve(data.y_test, test_prob, n_bins=10, strategy="quantile")

    perm = permutation_importance(
        model,
        data.X_test_te,
        data.y_test,
        scoring="average_precision",
        n_repeats=10,
        random_state=42,
        n_jobs=1,
    )
    permutation_rows = []
    for i, col in enumerate(MODEL_INPUT_COLUMNS):
        permutation_rows.append(
            {
                "feature": col,
                "key": MODEL_NAME_TO_KEY[col[:-3] if col.endswith("_te") else col],
                "mean": float(perm.importances_mean[i]),
                "std": float(perm.importances_std[i]),
            }
        )
    permutation_rows.sort(key=lambda row: row["mean"], reverse=True)

    gain = model.get_booster().get_score(importance_type="gain")
    gain_rows = [
        {
            "feature": col,
            "key": MODEL_NAME_TO_KEY[col[:-3] if col.endswith("_te") else col],
            "value": float(gain.get(col, 0.0)),
        }
        for col in MODEL_INPUT_COLUMNS
    ]
    gain_rows.sort(key=lambda row: row["value"], reverse=True)

    params = model.get_params()
    param_keys = [
        "n_estimators",
        "max_depth",
        "learning_rate",
        "min_child_weight",
        "subsample",
        "colsample_bytree",
        "reg_lambda",
        "scale_pos_weight",
        "tree_method",
        "eval_metric",
        "random_state",
    ]
    hyperparameters = {
        key: (float(params[key]) if isinstance(params[key], (float, np.floating)) else params[key])
        for key in param_keys
        if key in params
    }

    histogram_counts, histogram_edges = np.histogram(test_prob, bins=10, range=(0.0, 1.0))

    start_pred_prob = predict_frame(
        prepared, model, data.encoder, threshold=0.5
    )
    static_scored = start_pred_prob["dropout_prob"].to_numpy()
    static_positives = int((static_scored >= 0.5).sum())

    ENCODER_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(data.encoder, ENCODER_PATH)

    report: dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "model": {
            "name": type(model).__name__,
            "framework": "XGBoost",
            "params": hyperparameters,
            "feature_count": int(model.n_features_in_),
            "classes": [int(c) for c in model.classes_],
            "threshold": 0.5,
            "target_definition": (
                "1 = abandono; 0 = permanencia (Graduate o Enrolled agrupados)"
            ),
        },
        "dataset": {
            "raw_rows": int(len(prepared)),
            "scope_rows": int(prepared["in_scope"].sum()),
            "cohort_rows": int(prepared["in_model_cohort"].sum()),
            "excluded_rows": int((~prepared["in_model_cohort"]).sum()),
            "excluded_out_of_scope": int((~prepared["in_scope"]).sum()),
            "excluded_missing": int(
                (prepared["in_scope"] & ~prepared["in_model_cohort"]).sum()
            ),
            "dropout_rate": float(prepared.loc[prepared["in_model_cohort"], "actual_target"].mean()),
            "train_rows": int(len(data.X_train_te)),
            "test_rows": int(len(data.X_test_te)),
            "train_positive": int(data.y_train.sum()),
            "test_positive": int(data.y_test.sum()),
            "train_class_ratio": float((data.y_train == 0).sum() / data.y_train.sum()),
            "test_class_ratio": float((data.y_test == 0).sum() / data.y_test.sum()),
            "split": {
                "test_size": 0.2,
                "stratify": True,
                "random_state": 42,
            },
            "csv_rows_total": int(len(raw)),
            "static_predictions": {
                "rows": int(len(static_scored)),
                "positive_threshold_0_5": static_positives,
                "positive_rate": float(static_positives / len(static_scored)),
            },
        },
        "metrics": {
            "test": {
                **test_metrics,
                "brier": float(brier_score_loss(data.y_test, test_prob)),
                "log_loss": float(log_loss(data.y_test, test_prob)),
                "roc_auc_ci": bootstrap_ci(data.y_test, test_prob, "auc"),
                "ap_ci": bootstrap_ci(data.y_test, test_prob, "ap"),
                "f1_ci": bootstrap_ci(data.y_test, test_prob, "f1"),
            },
            "cv": cv_summary,
            "cv_folds": fold_rows,
        },
        "charts": {
            "roc": {"fpr": roc_x, "tpr": roc_y, "baseline": [0.0, 1.0]},
            "pr": {
                "recall": pr_x,
                "precision": pr_y,
                "baseline": float(data.y_test.mean()),
            },
            "confusion_matrix": {
                "matrix": cm.tolist(),
                "labels": ["Permanencia", "Deserción"],
            },
            "calibration": {
                "predicted": cal_pred.tolist(),
                "observed": cal_obs.tolist(),
            },
            "probability_histogram": {
                "counts": histogram_counts.tolist(),
                "edges": histogram_edges.tolist(),
            },
            "permutation_importance": permutation_rows,
            "gain_importance": gain_rows,
        },
        "timing": {
            "fit_seconds_cv_mean": float(np.mean(fit_times)),
            "fit_seconds_full_train": float(fit_seconds),
            "inference_ms_per_sample": float(1000 * inference_seconds / len(data.X_test_te)),
        },
        "versions": {
            "python": platform.python_version(),
            "xgboost": xgboost.__version__,
            "scikit_learn": sklearn.__version__,
            "pandas": pd.__version__,
            "numpy": np.__version__,
        },
        "files": {
            "model": str(MODEL_PATH),
            "model_sha256": sha256(MODEL_PATH),
            "encoder": str(ENCODER_PATH),
            "encoder_sha256": sha256(ENCODER_PATH),
        },
        "target_encoder": {
            "target_mean": float(data.encoder.target_mean_),
            "cv": 5,
            "smooth": "auto",
            "categories": {
                col: [str(v) for v in values]
                for col, values in zip(
                    CATEGORICAL_MODEL_FEATURES,
                    getattr(data.encoder, "categories_", []),
                    strict=False,
                )
            },
        },
    }

    REPORT_PATH.write_text(
        json.dumps(finite(report), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    print("Artefactos generados correctamente")
    print(f"  encoder : {ENCODER_PATH}")
    print(f"  informe : {REPORT_PATH}")
    print(
        "  test    : "
        f"AUC {test_metrics['auc']:.4f} | AP {test_metrics['ap']:.4f} | "
        f"F1 {test_metrics['f1']:.4f} | Recall {test_metrics['recall']:.4f}"
    )
    print(
        "  cv(5)   : "
        f"AP {cv_summary['ap']['mean']:.4f} "
        f"[{cv_summary['ap']['low']:.4f}, {cv_summary['ap']['high']:.4f}]"
    )
    print(
        f"  cohorte : {len(prepared):,} filas CSV | "
        f"{len(data.cohort):,} en cohorte | {len(prepared) - len(data.cohort):,} excluidas"
    )


if __name__ == "__main__":
    main()