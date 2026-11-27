from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
ENTRYPOINT = ROOT / "streamlit_app.py"


def _app() -> AppTest:
    return AppTest.from_file(str(ENTRYPOINT), default_timeout=40).run()


def test_student_page_has_all_28_fields() -> None:
    at = _app()
    assert not at.exception
    assert len(at.selectbox) == 8
    assert len(at.number_input) == 12
    assert len(at.segmented_control) == 8
    assert len(at.form_submit_button) == 1


def test_student_submission_returns_result() -> None:
    at = _app()
    at.form_submit_button[0].click().run()
    assert not at.exception
    result = at.session_state["survey_result"]
    assert result is not None
    assert 0.0 <= float(result["prediction"]["dropout_prob"]) <= 1.0
    assert len(result["contributions"]) == 8


def test_admin_login_and_dashboard() -> None:
    at = _app()
    at.switch_page("app_pages/admin.py").run()
    assert not at.exception
    assert at.text_input(key="login_user").value == ""
    at.text_input(key="login_user").set_value("admin")
    at.text_input(key="login_password").set_value("admin")
    at.form_submit_button[0].click().run()
    assert not at.exception
    assert at.session_state["admin_authenticated"] is True
    labels = [metric.label for metric in at.metric]
    assert "Registros" in labels
    assert "Riesgo alto" in labels


def test_admin_model_section() -> None:
    at = _app()
    at.switch_page("app_pages/admin.py").run()
    at.text_input(key="login_user").set_value("admin")
    at.text_input(key="login_password").set_value("admin")
    at.form_submit_button[0].click().run()
    at.segmented_control(key="admin_view").set_value("Modelo").run()
    assert not at.exception
    headings = [block.value for block in at.subheader]
    assert any("Ficha del modelo" in heading for heading in headings)
    labels = [metric.label for metric in at.metric]
    assert "AUC ROC" in labels
    assert "Precisión media (AP)" in labels