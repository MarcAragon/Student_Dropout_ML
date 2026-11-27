"""Process-wide initialization for Streamlit."""

from __future__ import annotations

import streamlit as st

from .artifacts import Artifacts, get_artifacts
from .database import ensure_database


@st.cache_resource(show_spinner=False)
def bootstrap() -> Artifacts:
    artifacts = get_artifacts()
    ensure_database(artifacts=artifacts)
    return artifacts