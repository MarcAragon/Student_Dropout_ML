from __future__ import annotations

import streamlit as st

from desercion.ui import inject_styles

st.set_page_config(
    page_title="Observatorio de permanencia",
    page_icon=":material/school:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False
if "survey_result" not in st.session_state:
    st.session_state.survey_result = None

inject_styles()

page = st.navigation(
    [
        st.Page(
            "app_pages/encuesta.py",
            title="Encuesta",
            icon=":material/edit_note:",
            default=True,
            help=(
                "Cuestionario de 28 variables académicas y socioeconómicas. "
                "Devuelve una probabilidad de deserción y guarda la respuesta de forma anónima."
            ),
        ),
        st.Page(
            "app_pages/admin.py",
            title="Administración",
            icon=":material/admin_panel_settings:",
            url_path="admin",
            help=(
                "Acceso restringido. Panel de riesgo, explorador de registros y ficha "
                "técnica del modelo XGBoost."
            ),
        ),
    ],
    position="hidden",
)

page.run()