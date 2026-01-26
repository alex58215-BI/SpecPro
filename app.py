#!/usr/bin/env python
import streamlit as st
from dotenv import load_dotenv

from core.i18n import translate


# Session defaults
st.session_state.setdefault("lang", "en")
st.session_state.setdefault("sidebar_product", "Altivar Process 6xx")
st.session_state.setdefault("sidebar_format", "masterspec")


# Load environment from .env (for saved settings) early
load_dotenv()

# Sidebar controls
st.sidebar.header("SpecPro")
st.sidebar.selectbox("Language", ["en", "es"], key="lang")
product = st.sidebar.selectbox(
    "Product",
    ["Altivar Process 6xx", "Altivar Process 9xx", "EAE"],
    index=["Altivar Process 6xx", "Altivar Process 9xx", "EAE"].index(
        st.session_state.get("sidebar_product", "Altivar Process 6xx")
    ),
    key="sidebar_product",
)
fmt = st.sidebar.selectbox(
    "Format",
    ["masterspec", "nbs", "freeformat"],
    index=["masterspec", "nbs", "freeformat"].index(
        st.session_state.get("sidebar_format", "masterspec")
    ),
    key="sidebar_format",
)

st.sidebar.page_link("pages/1_Generate_Spec.py", label="Generate")
st.sidebar.page_link("pages/4_Settings.py", label="Settings")


st.title(translate("welcome", st.session_state["lang"]))
st.write("SpecPro prototype app")
