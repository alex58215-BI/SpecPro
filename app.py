#!/usr/bin/env python
import streamlit as st

from core.i18n import translate

if "lang" not in st.session_state:
    st.session_state["lang"] = "en"

st.sidebar.selectbox("Language", ["en", "es"], key="lang")

st.title(translate("welcome", st.session_state["lang"]))
st.write("SpecPro prototype app")
