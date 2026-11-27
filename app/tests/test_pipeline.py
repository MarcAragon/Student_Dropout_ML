from __future__ import annotations

import numpy as np
import pytest
import xgboost as xgb
from scipy.special import expit

from desercion.artifacts import get_artifacts
from desercion.config import CSV_PATH
from desercion.pipeline import (
    build_encoded_frame,
    load_raw_data,
    local_contributions,
    new_record_frame,
    predict_record,
    prepare_static_data,
)
from desercion.schema import FEATURES, MODEL_INPUT_COLUMNS, label_for


def _default_values() -> dict[str, object]:
    return {feature.key: feature.default for feature in FEATURES}


def test_artifacts_match_schema() -> None:
    artifacts = get_artifacts()
    assert artifacts.feature_count == 28
    assert list(artifacts.model.feature_names_in_) == list(MODEL_INPUT_COLUMNS)
    assert set(artifacts.categories) == {
        "Marital status",
        "Application mode",
        "Course",
        "Mother's occupation",
        "Father's occupation",
    }


def test_report_reproduces_notebook_metrics() -> None:
    report = get_artifacts().report
    test = report["metrics"]["test"]
    assert test["auc"] == pytest.approx(0.917705, abs=5e-4)
    assert test["ap"] == pytest.approx(0.876229, abs=5e-4)
    assert test["f1"] == pytest.approx(0.806324, abs=5e-4)
    assert report["metrics"]["cv"]["ap"]["mean"] == pytest.approx(0.838297, abs=5e-4)
    assert sum(sum(row) for row in report["charts"]["confusion_matrix"]["matrix"]) == 813


def test_static_cohort_counts() -> None:
    raw = load_raw_data(CSV_PATH)
    prepared = prepare_static_data(raw)
    assert len(prepared) == 4424
    assert int(prepared["in_scope"].sum()) == 4244
    assert int(prepared["in_model_cohort"].sum()) == 4065
    assert int((~prepared["in_model_cohort"]).sum()) == 359
    assert prepared["exclusion_reason"].str.len().gt(0).sum() == 359


def test_default_prediction_is_valid() -> None:
    artifacts = get_artifacts()
    prediction = predict_record(_default_values(), artifacts.model, artifacts.encoder)
    assert 0.0 <= prediction["dropout_prob"] <= 1.0
    assert prediction["predicted_label"] in (0, 1)
    assert 0.5 <= prediction["confidence"] <= 1.0


def test_local_contributions_sum_to_logit_probability() -> None:
    artifacts = get_artifacts()
    values = _default_values()
    values["s1_approved"] = 2
    values["tuition_fees_up_to_date"] = 0
    frame = build_encoded_frame(new_record_frame(values), artifacts.encoder)
    dmatrix = xgb.DMatrix(frame, feature_names=list(frame.columns), missing=np.nan)
    contributions = artifacts.model.get_booster().predict(
        dmatrix, pred_contribs=True
    )[0]
    probability = float(artifacts.model.predict_proba(frame)[0, 1])
    assert float(expit(contributions.sum())) == pytest.approx(probability, abs=1e-6)

    top = local_contributions(values, artifacts.model, artifacts.encoder, top_n=5)
    assert len(top) == 5
    assert all(np.isfinite(float(row["contribution"])) for row in top)


def test_ordinal_labels_are_human_readable() -> None:
    assert label_for("previous_qualification", 7) == "Secundaria"
    assert label_for("mother_qualification", 20) == "Superior — pregrado / grado"
    assert label_for("gender", 0) == "Femenino"
    assert label_for("s1_approved", 6) == "6"