from __future__ import annotations

from typing import Any

import streamlit as st

from desercion import charts, schema, ui
from desercion.config import APP_NAME
from desercion.database import insert_survey
from desercion.pipeline import local_contributions, predict_record
from desercion.runtime import bootstrap

art = bootstrap()

ADMIN_PAGE = "app_pages/admin.py"


def _as_int(value: object, fallback: int = 0) -> int:
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, (int, float)):
        return int(value)
    return fallback


def _as_float(value: object, fallback: float = 0.0) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    return fallback


def _render_field(feature: schema.FeatureSpec) -> Any:
    widget_key = f"survey_{feature.key}"

    if feature.kind == "category":
        allowed = art.categories.get(feature.model_name)
        options = schema.options_for(feature.key, allowed)
        if not options:
            options = [str(value) for value in feature.options]
        default = feature.default if isinstance(feature.default, str) else options[0]
        if default not in options:
            default = options[0]
        return st.selectbox(
            feature.label,
            options,
            index=options.index(default),
            format_func=lambda value: schema.CATEGORICAL_OPTIONS[feature.key].get(
                str(value), str(value)
            ),
            help=feature.help,
            key=widget_key,
        )

    if feature.kind == "ordinal":
        options = [
            value for value in feature.options if isinstance(value, (int, float))
        ]
        options_int = [int(value) for value in options]
        default = _as_int(feature.default, options_int[0])
        if default not in options_int:
            default = options_int[0]
        return st.selectbox(
            feature.label,
            options_int,
            index=options_int.index(default),
            format_func=lambda value: schema.label_for(feature.key, value),
            help=feature.help,
            key=widget_key,
        )

    if feature.kind == "binary":
        return st.segmented_control(
            feature.label,
            options=[0, 1],
            default=_as_int(feature.default),
            format_func=lambda value: schema.BINARY_LABELS[feature.key][int(value)],
            required=True,
            help=feature.help,
            key=widget_key,
            width="stretch",
        )

    if feature.kind == "integer":
        return st.number_input(
            feature.label,
            min_value=_as_int(feature.min_value, 0),
            max_value=_as_int(feature.max_value, 100),
            value=_as_int(feature.default),
            step=_as_int(feature.step, 1),
            help=feature.help,
            key=widget_key,
        )

    return st.number_input(
        feature.label,
        min_value=_as_float(feature.min_value, 0.0),
        max_value=_as_float(feature.max_value, 100.0),
        value=_as_float(feature.default),
        step=_as_float(feature.step, 0.1),
        format="%.1f",
        help=feature.help,
        key=widget_key,
    )


def _reset_survey() -> None:
    st.session_state.survey_result = None
    for feature in schema.FEATURES:
        st.session_state.pop(f"survey_{feature.key}", None)


with st.container(horizontal=True, horizontal_alignment="right", gap="small"):
    st.page_link(
        ADMIN_PAGE,
        label="Acceso administración",
        icon=":material/lock:",
        help="Área reservada para el equipo de permanencia.",
    )

ui.student_hero()

st.caption(
    "El cálculo ocurre en el servidor. La respuesta se guarda sin nombre ni documento, "
    "con un identificador anónimo, para actualizar el mapa de permanencia."
)

values: dict[str, Any] = {}

with st.form("student_survey", border=False, clear_on_submit=False):
    for group in schema.FEATURE_GROUPS:
        group_features = [f for f in schema.FEATURES if f.group == group]
        st.subheader(group, icon=schema.GROUP_ICONS[group])
        st.caption(schema.GROUP_CAPTIONS[group])
        with st.grid(2, min_column_width=300, gap="medium"):
            for feature in group_features:
                values[feature.key] = _render_field(feature)
        if group != schema.FEATURE_GROUPS[-1]:
            st.divider()

    submitted = st.form_submit_button(
        "Calcular mi riesgo",
        type="primary",
        icon=":material/arrow_forward:",
        width="stretch",
    )

if submitted:
    st.session_state.survey_result = None
    errors: list[str] = []
    if values["s1_approved"] > values["s1_enrolled"]:
        errors.append("Las unidades aprobadas en S1 no pueden superar las matriculadas.")
    if values["s1_without_evaluations"] > values["s1_enrolled"]:
        errors.append("Las unidades sin evaluación en S1 no pueden superar las matriculadas.")
    if not 0 <= values["s1_grade"] <= 20:
        errors.append("La nota media de S1 debe estar entre 0 y 20.")
    if not 0 <= values["previous_qualification_grade"] <= 200:
        errors.append("La nota de titulación previa debe estar entre 0 y 200.")
    if not 0 <= values["admission_grade"] <= 200:
        errors.append("La nota de admisión debe estar entre 0 y 200.")

    if errors:
        st.error("Revisa los datos antes de enviar el cuestionario.")
        for message in errors:
            st.write(f"— {message}")
    else:
        in_scope = bool(values["s1_enrolled"] > 0)
        in_model_cohort = in_scope
        exclusion_reason = (
            None if in_scope else "Sin unidades matriculadas en S1"
        )
        if not in_scope:
            st.warning(
                "El modelo se entrenó con estudiantes que matricularon unidades en ambos "
                "semestres. Sin matrícula en S1, la estimación queda fuera de su dominio "
                "y debe leerse solo como orientación."
            )

        prediction = predict_record(values, art.model, art.encoder)
        contributions = local_contributions(
            values, art.model, art.encoder, top_n=8
        )
        saved_id: int | None = None
        try:
            saved_id = insert_survey(
                values,
                prediction,
                art,
                in_scope=in_scope,
                in_model_cohort=in_model_cohort,
                exclusion_reason=exclusion_reason,
            )
            st.toast("Respuesta registrada en el panel de permanencia.", icon=":material/check_circle:")
        except Exception:
            st.error(
                "La predicción se calculó, pero no se pudo guardar la respuesta. "
                "Inténtalo de nuevo más tarde."
            )

        st.session_state.survey_result = {
            "values": values,
            "prediction": prediction,
            "contributions": contributions,
            "saved_id": saved_id,
            "in_model_cohort": in_model_cohort,
        }

result = st.session_state.survey_result
if result:
    prediction = result["prediction"]
    prob = float(prediction["dropout_prob"])
    confidence = float(prediction["confidence"])
    with st.container(border=True):
        with st.grid(2, min_column_width=320, gap="large"):
            with st.container():
                st.echarts_chart(
                    charts.gauge_spec(prob),
                    height=280,
                    alt=f"Medidor de probabilidad de deserción: {prob * 100:.1f}%.",
                )
            with st.container():
                st.html(ui.verdict_html(prob, confidence, result["saved_id"]))
                if prob >= 0.5:
                    st.caption(
                        "La probabilidad supera el umbral de decisión de 0.5. "
                        "El resultado es una señal para conversar con tutoría o bienestar estudiantil."
                    )
                else:
                    st.caption(
                        "La probabilidad está por debajo del umbral de decisión de 0.5. "
                        "Sostener la asistencia, la matrícula y el rendimiento sigue siendo la mejor protección."
                    )

        if not result["in_model_cohort"]:
            st.warning(
                "Este registro está fuera del cohorte de entrenamiento y se excluye de las "
                "estadísticas del modelo, aunque queda guardado para seguimiento."
            )

        st.divider()
        st.subheader("Qué señales pesan en tu caso", icon=":material/insights:")
        st.caption(
            "Barras a la derecha: la señal empuja la probabilidad hacia la deserción. "
            "Barras a la izquierda: la señal empuja hacia la permanencia. "
            "El largo indica fuerza, no puntos porcentuales."
        )
        st.echarts_chart(
            charts.contributions_spec(result["contributions"]),
            height=350,
            alt="Contribución de las principales variables a la predicción individual.",
        )

    with st.container(horizontal=True, horizontal_alignment="right"):
        st.button(
            "Registrar otra encuesta",
            icon=":material/restart_alt:",
            on_click=_reset_survey,
        )

ui.footer_note(
    f"{APP_NAME} · Modelo XGBoost entrenado con datos históricos UCI #697. "
    "La estimación es orientativa y no sustituye el acompañamiento académico."
)