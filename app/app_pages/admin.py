from __future__ import annotations

import hmac
from typing import Any

import pandas as pd
import streamlit as st

from desercion import analytics, charts, schema, ui
from desercion.artifacts import Artifacts
from desercion.config import (
    ADMIN_PASSWORD,
    ADMIN_USER,
    APP_NAME,
    IS_DEFAULT_ADMIN,
    TARGET_LABELS,
)
from desercion.database import (
    list_courses,
    load_recent_surveys,
    load_response,
    load_responses,
)
from desercion.pipeline import local_contributions, values_from_record
from desercion.runtime import bootstrap

art = bootstrap()

SURVEY_PAGE = "app_pages/encuesta.py"
SOURCE_OPTIONS = {
    "Todas las fuentes": "todas",
    "Histórico CSV": "historico",
    "Encuestas web": "encuestas",
}
UNIVERSES = ["Cohorte del modelo", "Todos los registros"]


def _login() -> None:
    with st.container(horizontal=True, horizontal_alignment="right", gap="small"):
        st.page_link(
            SURVEY_PAGE,
            label="Volver a la encuesta",
            icon=":material/arrow_back:",
        )

    st.write("")
    with st.grid(2, min_column_width=360, gap="large", vertical_alignment="center"):
        with st.container():
            ui.login_art()
        with st.container(border=True):
            st.subheader("Ingreso administrativo", icon=":material/lock:")
            st.caption("Acceso reservado al equipo de permanencia estudiantil.")
            with st.form("admin_login", border=False):
                user = st.text_input("Usuario", key="login_user", autocomplete="username")
                password = st.text_input(
                    "Contraseña",
                    type="password",
                    key="login_password",
                    autocomplete="current-password",
                )
                submitted = st.form_submit_button(
                    "Entrar",
                    type="primary",
                    icon=":material/login:",
                    width="stretch",
                )
            if submitted:
                ok_user = hmac.compare_digest(str(user), str(ADMIN_USER))
                ok_password = hmac.compare_digest(str(password), str(ADMIN_PASSWORD))
                if ok_user and ok_password:
                    st.session_state.admin_authenticated = True
                    st.session_state.admin_user = str(user)
                    st.rerun()
                else:
                    st.error("Usuario o contraseña incorrectos.")
            if IS_DEFAULT_ADMIN:
                st.caption(
                    "Credenciales iniciales: admin / admin. "
                    "Cámbialas con DESERCION_ADMIN_USER y DESERCION_ADMIN_PASSWORD."
                )
    ui.footer_note(
        f"{APP_NAME} · Acceso restringido. No compartas las credenciales del panel."
    )


if not st.session_state.get("admin_authenticated", False):
    _login()
    st.stop()


def _logout() -> None:
    st.session_state.admin_authenticated = False
    st.session_state.admin_user = None


@st.cache_data(ttl="1h", show_spinner=False)
def _courses() -> list[str]:
    return list_courses()


def _filter_controls(prefix: str) -> tuple[bool, str, list[str], bool]:
    courses = _courses()
    with st.container(horizontal=True, vertical_alignment="bottom", gap="medium"):
        universe = st.segmented_control(
            "Universo",
            UNIVERSES,
            default=UNIVERSES[0],
            key=f"{prefix}_universe",
            required=True,
        )
        source_label = st.selectbox(
            "Fuente",
            list(SOURCE_OPTIONS.keys()),
            key=f"{prefix}_source",
            width=190,
        )
        selected_courses = st.multiselect(
            "Curso",
            options=courses,
            default=[],
            format_func=lambda value: schema.COURSE_SHORT.get(str(value), str(value)),
            placeholder="Todos los cursos",
            key=f"{prefix}_courses",
            width=250,
        )
        high_only = st.toggle("Solo riesgo alto", key=f"{prefix}_high")
    return universe == UNIVERSES[0], SOURCE_OPTIONS[source_label], selected_courses, high_only


def _chart_card(
    title: str,
    caption: str,
    spec: dict[str, Any],
    *,
    alt: str,
    height: int = 330,
    icon: str = ":material/insights:",
) -> None:
    with st.container(border=True, height="stretch"):
        st.subheader(title, icon=icon)
        st.caption(caption)
        st.echarts_chart(spec, height=height, alt=alt)


def _kpi_row(data: pd.DataFrame) -> None:
    k = analytics.kpis(data)
    with st.container(horizontal=True):
        st.metric(
            "Registros",
            f"{k['total']:,}",
            border=True,
            help="Filas que cumplen los filtros activos.",
        )
        st.metric(
            "Riesgo alto",
            f"{k['high_risk']:,}",
            border=True,
            help=f"{k['high_risk_pct']:.1f}% de la selección supera el umbral 0.5.",
        )
        st.metric(
            "Tasa real",
            "—" if k["actual_rate"] is None else f"{k['actual_rate']:.1f}%",
            border=True,
            help="Deserción observada en los registros históricos de la selección.",
        )
        st.metric(
            "Riesgo medio",
            f"{k['avg_risk']:.1f}%",
            border=True,
            help="Promedio de la probabilidad estimada.",
        )
        st.metric(
            "Confianza media",
            f"{k['avg_confidence']:.1f}%",
            border=True,
            help="Promedio de la probabilidad asignada a la etiqueta mostrada.",
        )
    st.caption(
        f"Actualizado a las {k['last_update']} UTC · "
        f"{k['live']} encuestas web en la selección · actualización automática cada 5 s."
    )


@st.fragment(run_every="5s")
def _dashboard(artifacts: Artifacts) -> None:
    cohort_only, source, courses, high_only = _filter_controls("dash")
    raw = load_responses(
        cohort_only=cohort_only,
        source=source,
        courses=courses,
        high_risk_only=high_only,
    )
    if raw.empty:
        st.info(
            "No hay registros con estos filtros. Prueba con el universo completo o "
            "espera una encuesta nueva."
        )
        return

    data = analytics.enrich(raw)
    if cohort_only:
        ds = artifacts.report["dataset"]
        st.caption(
            f"Cohorte de modelado: {ds['cohort_rows']:,} filas evaluables. "
            f"La vista «Todos los registros» incluye las {ds['excluded_rows']:,} filas "
            "fuera de cohorte."
        )
    _kpi_row(data)

    with st.grid(2, min_column_width=400, gap="medium"):
        _chart_card(
            "El mapa del riesgo",
            "Cada punto es un estudiante. El color y la altura indican la probabilidad estimada.",
            charts.scatter_spec(analytics.scatter_points(data)),
            alt="Dispersión de unidades aprobadas en S1 frente a la probabilidad de deserción.",
            height=330,
            icon=":material/scatter_plot:",
        )
        _chart_card(
            "Distribución del riesgo",
            "Cuántos estudiantes se concentran en cada tramo de probabilidad.",
            charts.histogram_spec(analytics.risk_distribution(data)),
            alt="Histograma de estudiantes por tramo de probabilidad de deserción.",
            height=330,
            icon=":material/bar_chart:",
        )

    course_data, course_has_actual = analytics.course_summary(data)
    s1_data, s1_has_actual = analytics.s1_summary(data)
    with st.grid(2, min_column_width=400, gap="medium"):
        _chart_card(
            "Riesgo por curso",
            "Los cursos se ordenan por riesgo medio estimado. La barra ocre aparece cuando hay desenlace histórico.",
            charts.course_risk_spec(course_data, show_actual=course_has_actual),
            alt="Riesgo medio estimado y tasa real de deserción por curso.",
            height=355,
            icon=":material/school:",
        )
        _chart_card(
            "La trayectoria de S1",
            "Riesgo estimado y deserción observada según las unidades aprobadas en el primer semestre.",
            charts.trend_spec(
                s1_data,
                x_name="Unidades aprobadas en S1",
                show_actual=s1_has_actual,
            ),
            alt="Riesgo de deserción por tramo de unidades aprobadas en el primer semestre.",
            height=355,
            icon=":material/menu_book:",
        )

    matrix = analytics.actual_vs_predicted(data)
    with st.grid(2, min_column_width=400, gap="medium"):
        _chart_card(
            "Condiciones que acompañan",
            "Riesgo medio según beca, deuda pendiente y estado de la matrícula.",
            charts.conditions_spec(analytics.conditions_summary(data)),
            alt="Riesgo medio de deserción según beca, deuda y matrícula al día.",
            height=310,
            icon=":material/family_restroom:",
        )
        with st.container(border=True, height="stretch"):
            st.subheader("Predicción frente a desenlace", icon=":material/compare_arrows:")
            st.caption("Solo registros históricos con desenlace conocido.")
            if matrix is None:
                st.info(
                    "La selección no contiene desenlaces históricos. Cambia la fuente "
                    "a histórico o desactiva la cohorte para ver esta matriz."
                )
            else:
                st.echarts_chart(
                    charts.actual_predicted_spec(matrix),
                    height=310,
                    alt="Matriz de desenlace real frente a predicción del modelo.",
                )

    recent_raw = load_recent_surveys(6)
    with st.grid(2, min_column_width=400, gap="medium"):
        with st.container(border=True, height="stretch"):
            st.subheader("Últimas encuestas", icon=":material/bolt:")
            st.caption("Entradas nuevas registradas desde la página del estudiante.")
            if recent_raw.empty:
                st.caption(
                    "Todavía no hay encuestas web. El histórico del CSV ya está cargado "
                    "y se actualiza solo cuando alguien envía el cuestionario."
                )
            else:
                recent = analytics.recent_activity(analytics.enrich(recent_raw), limit=6)
                st.dataframe(
                    recent.drop(columns=["Origen"]),
                    hide_index=True,
                    height=280,
                    column_config={
                        "ID": st.column_config.NumberColumn("ID", width="small"),
                        "Riesgo %": st.column_config.NumberColumn("Riesgo", format="%.1f%%"),
                        "Confianza %": st.column_config.NumberColumn(
                            "Confianza", format="%.1f%%"
                        ),
                    },
                    alt="Últimas encuestas web con riesgo y confianza.",
                )
        _chart_card(
            "Señales globales del modelo",
            "Caída de la precisión media (AP) al permutar cada variable en el conjunto de test.",
            charts.importance_spec(artifacts.report, "permutation"),
            alt="Importancia por permutación de las variables del modelo.",
            height=310,
            icon=":material/account_tree:",
        )


def _record_detail(record: pd.Series, artifacts: Artifacts) -> None:
    prob = float(record["dropout_prob"])
    confidence = float(record["confidence"])
    is_cohort = bool(record["in_model_cohort"])
    actual = record.get("actual_target")
    actual_label = (
        "Sin desenlace conocido"
        if actual is None or pd.isna(actual)
        else TARGET_LABELS[int(actual)]
    )
    created = pd.to_datetime(record.get("created_at"), errors="coerce", utc=True)
    when = created.strftime("%Y-%m-%d %H:%M UTC") if pd.notna(created) else "—"

    with st.container(border=True):
        st.subheader(f"Registro #{int(record['id'])}", icon=":material/person_search:")
        with st.grid(2, min_column_width=320, gap="large"):
            with st.container():
                st.echarts_chart(
                    charts.gauge_spec(prob, label="Riesgo estimado"),
                    height=230,
                    alt=f"Riesgo estimado del registro: {prob * 100:.1f}%.",
                )
            with st.container():
                st.html(ui.risk_pill(prob))
                st.html(
                    ui.detail_grid(
                        [
                            ("Curso", schema.COURSE_SHORT.get(str(record["course"]), str(record["course"]))),
                            ("Fuente", "Encuesta web" if record["source"] == "encuesta" else "Histórico CSV"),
                            ("Fecha", when),
                            ("Desenlace real", actual_label),
                            ("Confianza", f"{confidence * 100:.1f}%"),
                            ("Cohorte del modelo", "Sí" if is_cohort else "No"),
                            ("Umbral", f"{float(record.get('threshold', 0.5)):.2f}"),
                            ("Modelo", str(record.get("model_version") or "—")),
                        ]
                    )
                )
                if not is_cohort:
                    st.warning(
                        f"Fuera del cohorte: {record.get('exclusion_reason') or 'condición no modelada'}."
                    )

        values = values_from_record(record.to_dict())
        contribs = local_contributions(values, artifacts.model, artifacts.encoder, top_n=10)
        st.divider()
        st.subheader("Factores de esta estimación", icon=":material/insights:")
        st.caption(
            "Contribuciones en log-odds calculadas con el modelo actual. "
            "Derecha: empuja hacia la deserción; izquierda: empuja hacia la permanencia."
        )
        st.echarts_chart(
            charts.contributions_spec(contribs),
            height=330,
            alt="Contribución local de las variables para este registro.",
        )

        with st.expander("Ficha completa · 28 variables"):
            rows = []
            for feature in schema.FEATURES:
                rows.append(
                    {
                        "Variable": feature.label,
                        "Grupo": feature.group,
                        "Valor": schema.label_for(feature.key, record.get(feature.key)),
                    }
                )
            st.dataframe(
                pd.DataFrame(rows),
                hide_index=True,
                column_config={"Variable": st.column_config.TextColumn(width="large")},
                alt="Las 28 variables del registro seleccionado.",
            )


def _records(artifacts: Artifacts) -> None:
    st.subheader("Explorador de registros", icon=":material/table_rows:")
    st.caption(
        "Cada fila incluye la etiqueta del modelo y la probabilidad. "
        "Pulsa Ver en una fila para abrir la lectura individual."
    )
    cohort_only, source, courses, high_only = _filter_controls("rec")
    raw = load_responses(
        cohort_only=cohort_only,
        source=source,
        courses=courses,
        high_risk_only=high_only,
    )
    if raw.empty:
        st.info("No hay registros con estos filtros.")
        return

    data = analytics.enrich(raw)
    if cohort_only:
        ds = artifacts.report["dataset"]
        st.caption(
            f"Cohorte de modelado: {ds['cohort_rows']:,} filas. "
            f"«Todos los registros» añade {ds['excluded_rows']:,} filas fuera de cohorte."
        )
    view = analytics.records_view(data)
    display = view.copy()
    display.insert(0, "Detalle", "Ver")

    def _open_record() -> None:
        click = st.session_state.get("record_action")
        if click is None:
            return
        row = int(click["row"])
        if 0 <= row < len(display):
            st.session_state.selected_record_id = int(display.iloc[row]["ID"])

    def _close_record() -> None:
        st.session_state.selected_record_id = None

    with st.container(horizontal=True, horizontal_alignment="right", gap="small"):
        st.download_button(
            "Descargar CSV",
            data=raw.to_csv(index=False).encode("utf-8"),
            file_name="registros_desercion.csv",
            mime="text/csv",
            icon=":material/download:",
        )
    st.dataframe(
        display,
        hide_index=True,
        height=470,
        column_config={
            "Detalle": st.column_config.ButtonColumn(
                "Detalle",
                width="small",
                type="secondary",
                on_click=_open_record,
                key="record_action",
            ),
            "ID": st.column_config.NumberColumn("ID", width="small"),
            "Edad": st.column_config.NumberColumn("Edad", format="%d"),
            "Aprobadas S1": st.column_config.NumberColumn("Aprobadas S1", format="%d"),
            "Riesgo %": st.column_config.ProgressColumn(
                "Riesgo",
                min_value=0,
                max_value=100,
                format="%.1f%%",
            ),
            "Confianza %": st.column_config.NumberColumn("Confianza", format="%.1f%%"),
        },
        alt="Tabla de registros con riesgo, etiqueta y desenlace conocido.",
    )
    selected_id = st.session_state.get("selected_record_id")
    if selected_id is None:
        st.caption("Pulsa Ver en una fila para ver el detalle y las contribuciones locales.")
        return
    record = load_response(int(selected_id))
    if record is None:
        st.warning("El registro seleccionado ya no está disponible.")
        return
    with st.container(horizontal=True, horizontal_alignment="right", gap="small"):
        st.button(
            "Cerrar detalle",
            icon=":material/close:",
            on_click=_close_record,
            type="tertiary",
        )
    _record_detail(record, artifacts)


def _format_pct(value: float) -> str:
    return f"{value * 100:.1f}%"


def _model(artifacts: Artifacts) -> None:
    report = artifacts.report
    model = report["model"]
    dataset = report["dataset"]
    metrics = report["metrics"]
    test = metrics["test"]

    st.subheader("Ficha del modelo", icon=":material/model_training:")
    st.caption(
        "XGBoost entrenado para estimar la probabilidad de deserción. "
        "El umbral de decisión es 0.5 y el conjunto de test no se usó para ajustar hiperparámetros."
    )

    with st.grid(3, min_column_width=220, gap="medium"):
        st.metric(
            "AUC ROC",
            f"{test['auc']:.3f}",
            border=True,
            height="stretch",
            help=(
                f"IC 95% bootstrap: {test['roc_auc_ci']['low']:.3f}–"
                f"{test['roc_auc_ci']['high']:.3f}."
            ),
        )
        st.metric(
            "Precisión media (AP)",
            f"{test['ap']:.3f}",
            border=True,
            height="stretch",
            help=(
                f"IC 95% bootstrap: {test['ap_ci']['low']:.3f}–{test['ap_ci']['high']:.3f}. "
                "Métrica principal de selección."
            ),
        )
        st.metric(
            "F1",
            f"{test['f1']:.3f}",
            border=True,
            height="stretch",
            help="Umbral 0.5.",
        )
        st.metric(
            "Exhaustividad",
            f"{test['recall']:.3f}",
            border=True,
            height="stretch",
            help="Proporción de estudiantes que desertaron y recibieron una alerta.",
        )
        st.metric(
            "Precisión",
            f"{test['precision']:.3f}",
            border=True,
            height="stretch",
            help="Proporción de alertas que corresponden a abandono real.",
        )
        st.metric(
            "Exactitud balanceada",
            f"{test['bal_acc']:.3f}",
            border=True,
            height="stretch",
            help="Promedio del recall de ambas clases.",
        )

    st.caption(
        f"Evaluación sobre {dataset['test_rows']:,} estudiantes de test "
        f"({dataset['test_positive']:,} deserciones). "
        f"Brier {test['brier']:.3f} · log loss {test['log_loss']:.3f} · "
        f"umbral {model['threshold']:.2f}."
    )

    with st.expander("Cómo leer estas métricas"):
        st.markdown(
            """
            **AUC ROC** mide la capacidad de ordenar estudiantes con y sin deserción;
            0.5 es azar y 1.0 es separación perfecta. **Average precision** resume la curva
            precisión–recall y es más informativa cuando la clase positiva es minoritaria.
            **Recall** indica qué proporción de quienes desertaron recibió una alerta;
            **precisión**, qué proporción de las alertas correspondió a deserción real.
            **F1** equilibra ambas. **Balanced accuracy** promedia el acierto en las dos clases.
            """
        )

    with st.grid(2, min_column_width=400, gap="medium"):
        _chart_card(
            "Curva ROC",
            "Cuanto más cerca de la esquina superior izquierda, mejor separación.",
            charts.roc_spec(report),
            alt="Curva ROC del modelo XGBoost en el conjunto de test.",
            height=330,
            icon=":material/timeline:",
        )
        _chart_card(
            "Curva precisión–recall",
            "La línea punteada es la prevalencia de deserción en test.",
            charts.pr_spec(report),
            alt="Curva precisión-recall del modelo XGBoost en test.",
            height=330,
            icon=":material/trending_up:",
        )

    with st.grid(2, min_column_width=400, gap="medium"):
        _chart_card(
            "Matriz de confusión",
            "Conteos en test con el umbral 0.5.",
            charts.confusion_spec(report),
            alt="Matriz de confusión del modelo en test.",
            height=330,
            icon=":material/grid_view:",
        )
        _chart_card(
            "Calibración",
            "Probabilidad estimada frente a frecuencia observada. La diagonal es calibración perfecta.",
            charts.calibration_spec(report),
            alt="Curva de calibración del modelo.",
            height=330,
            icon=":material/balance:",
        )

    st.divider()
    st.subheader("Qué variables pesan", icon=":material/account_tree:")
    st.caption(
        "La importancia por permutación mide cuánto cae la precisión media (AP) al romper una variable. "
        "La ganancia reparte la mejora de los árboles y no es causal."
    )
    importance_mode = st.segmented_control(
        "Medida de importancia",
        ["Permutación", "Ganancia"],
        default="Permutación",
        required=True,
        key="model_importance_mode",
        width="stretch",
    )
    mode = "gain" if importance_mode == "Ganancia" else "permutation"
    st.echarts_chart(
        charts.importance_spec(report, mode),
        height=380,
        alt="Importancia de las variables del modelo.",
    )

    st.divider()
    st.subheader("Validación cruzada y ficha técnica", icon=":material/rule:")
    st.caption(
        "La validación cruzada se hizo con 5 folds estratificados sobre el entrenamiento, "
        "con la misma codificación objetivo del modelado."
    )
    cv_rows = []
    cv = metrics["cv"]
    for key, label in [
        ("auc", "AUC"),
        ("ap", "Precisión media (AP)"),
        ("recall", "Exhaustividad"),
        ("precision", "Precisión"),
        ("f1", "F1"),
        ("bal_acc", "Exactitud balanceada"),
    ]:
        cv_rows.append(
            {
                "Métrica": label,
                "Media": f"{cv[key]['mean']:.4f}",
                "IC 95%": f"{cv[key]['low']:.4f} – {cv[key]['high']:.4f}",
            }
        )
    st.dataframe(pd.DataFrame(cv_rows), hide_index=True, alt="Métricas de validación cruzada.")

    with st.grid(2, min_column_width=360, gap="medium"):
        with st.container():
            st.markdown("**Modelo**")
            st.table(
                {
                    "Algoritmo": str(model["name"]),
                    "Framework": f"XGBoost {report['versions']['xgboost']}",
                    "Árboles": str(model["params"]["n_estimators"]),
                    "Profundidad": str(model["params"]["max_depth"]),
                    "Learning rate": f"{model['params']['learning_rate']:.4f}",
                    "Scale pos weight": f"{model['params']['scale_pos_weight']:.3f}",
                    "Variables": str(model["feature_count"]),
                    "Umbral": f"{model['threshold']:.2f}",
                },
                border="horizontal",
            )
        with st.container():
            st.markdown("**Datos**")
            st.table(
                {
                    "Filas del CSV": f"{dataset['raw_rows']:,}",
                    "Cohorte modelado": f"{dataset['cohort_rows']:,}",
                    "Excluidas": f"{dataset['excluded_rows']:,}",
                    "Deserción histórica": _format_pct(dataset["dropout_rate"]),
                    "Train / test": f"{dataset['train_rows']:,} / {dataset['test_rows']:,}",
                    "Positivos train / test": f"{dataset['train_positive']} / {dataset['test_positive']}",
                    "Semilla de split": str(dataset["split"]["random_state"]),
                },
                border="horizontal",
            )

    st.markdown("**Cómo se construyó**")
    st.markdown(
        f"""
        1. **Limpieza.** Se excluyeron {dataset['excluded_out_of_scope']} filas sin matrícula
           en S1 o S2 y {dataset['excluded_missing']} filas con datos de cualificación ausentes.
        2. **Codificación objetivo.** Las cinco variables nominales se codificaron con
           `TargetEncoder` y validación cruzada de 5 folds para evitar fuga directa del objetivo.
        3. **Partición.** 80% entrenamiento y 20% test, estratificada por deserción, semilla 42.
        4. **Búsqueda.** 15 combinaciones de hiperparámetros con `RandomizedSearchCV`,
           5 folds y Average Precision como criterio.
        5. **Modelo final.** XGBoost de {model['params']['n_estimators']} árboles, profundidad
           {model['params']['max_depth']} y `scale_pos_weight` {model['params']['scale_pos_weight']:.3f}.
        6. **Evaluación.** Métricas de test, curvas ROC/PR, calibración, matriz de confusión
           e importancia por permutación.
        """
    )

    with st.expander("Las 28 variables del modelo"):
        rows = []
        for feature in schema.FEATURES:
            transform = (
                "Target encoding"
                if feature.model_role == "target_encoded"
                else "Ordinal / numérica"
            )
            rows.append(
                {
                    "Variable": feature.model_name,
                    "Nombre en la app": feature.label,
                    "Grupo": feature.group,
                    "Tipo": feature.kind,
                    "Transformación": transform,
                }
            )
        st.dataframe(
            pd.DataFrame(rows),
            hide_index=True,
            height=380,
            column_config={"Variable": st.column_config.TextColumn(width="medium")},
            alt="Inventario de las 28 variables del modelo.",
        )

    with st.expander("Trazabilidad y versiones"):
        files = report["files"]
        st.table(
            {
                "Generado": str(report["generated_at"]),
                "Python": str(report["versions"]["python"]),
                "scikit-learn": str(report["versions"]["scikit_learn"]),
                "pandas": str(report["versions"]["pandas"]),
                "numpy": str(report["versions"]["numpy"]),
                "SHA-256 modelo": str(files["model_sha256"]),
                "SHA-256 encoder": str(files["encoder_sha256"]),
                "Tiempo de inferencia": f"{report['timing']['inference_ms_per_sample']:.4f} ms/muestra",
            },
            border="horizontal",
        )

    st.warning(
        "**Lectura crítica.** El modelo se entrenó con un dataset histórico de una institución "
        "portuguesa (UCI #697). No es una herramienta causal ni un diagnóstico individual: "
        "las contribuciones muestran asociaciones del modelo, no efectos. La etiqueta agrupa "
        "“Graduate” y “Enrolled” como permanencia. La confianza mostrada no es una probabilidad "
        "calibrada de acierto. Úsalo para priorizar acompañamiento, nunca para excluir a un estudiante."
    )


with st.container(horizontal=True, horizontal_alignment="right", vertical_alignment="center", gap="small"):
    st.caption(f"Sesión · {st.session_state.get('admin_user') or ADMIN_USER}")
    st.page_link(
        SURVEY_PAGE,
        label="Ir a la encuesta",
        icon=":material/edit_note:",
    )
    st.button(
        "Salir",
        icon=":material/logout:",
        on_click=_logout,
        type="tertiary",
    )

ui.admin_header()
view = st.segmented_control(
    "Sección",
    ["Panel", "Registros", "Modelo"],
    default="Panel",
    required=True,
    key="admin_view",
    label_visibility="collapsed",
    width="stretch",
    format_func=lambda value: {
        "Panel": ":material/dashboard:  Panel",
        "Registros": ":material/table_rows:  Registros",
        "Modelo": ":material/model_training:  Modelo",
    }[value],
)

if view == "Registros":
    _records(art)
elif view == "Modelo":
    _model(art)
else:
    _dashboard(art)