from __future__ import annotations

from pathlib import Path

from desercion.artifacts import get_artifacts
from desercion.database import (
    ensure_database,
    insert_survey,
    load_recent_surveys,
    load_response,
    load_responses,
    total_counts,
)
from desercion.pipeline import predict_record
from desercion.schema import FEATURES


def _values() -> dict[str, object]:
    values = {feature.key: feature.default for feature in FEATURES}
    values["s1_approved"] = 6
    values["s1_enrolled"] = 6
    values["s1_evaluations"] = 6
    return values


def test_seed_all_static_rows(tmp_path: Path) -> None:
    db = tmp_path / "app.db"
    artifacts = get_artifacts()
    ensure_database(db_path=db, artifacts=artifacts)
    counts = total_counts(db_path=db)
    assert counts == {"static": 4424, "total": 4424, "cohort": 4065}

    cohort = load_responses(cohort_only=True, db_path=db)
    everyone = load_responses(cohort_only=False, db_path=db)
    assert len(cohort) == 4065
    assert len(everyone) == 4424
    assert set(cohort["source"]) == {"static"}
    assert cohort["dropout_prob"].between(0, 1).all()
    assert cohort["predicted_label"].isin([0, 1]).all()

    idempotent = total_counts(db_path=db)
    ensure_database(db_path=db, artifacts=artifacts)
    assert total_counts(db_path=db) == idempotent


def test_live_insert_and_filters(tmp_path: Path) -> None:
    db = tmp_path / "app.db"
    artifacts = get_artifacts()
    ensure_database(db_path=db, artifacts=artifacts)
    before = total_counts(db_path=db)["total"]

    values = _values()
    prediction = predict_record(values, artifacts.model, artifacts.encoder)
    response_id = insert_survey(values, prediction, artifacts, db_path=db)
    after = total_counts(db_path=db)["total"]
    assert after == before + 1

    record = load_response(response_id, db_path=db)
    assert record is not None
    assert record["source"] == "encuesta"
    assert record["in_model_cohort"] == 1
    assert record["dropout_prob"] == prediction["dropout_prob"]

    recent = load_recent_surveys(3, db_path=db)
    assert len(recent) == 1
    assert int(recent.iloc[0]["id"]) == response_id

    course = str(record["course"])
    filtered = load_responses(cohort_only=True, courses=[course], db_path=db)
    assert not filtered.empty
    assert set(filtered["course"]) == {course}

    high_risk = load_responses(cohort_only=True, high_risk_only=True, db_path=db)
    assert not high_risk.empty
    assert set(high_risk["predicted_label"]) == {1}