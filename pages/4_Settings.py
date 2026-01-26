import os
from typing import Dict

import streamlit as st
from dotenv import load_dotenv

from core.i18n import translate


lang = st.session_state.get("lang", "en")

st.title(translate("ui.settings.title", lang))

# Model/API settings
st.subheader("Model")
st.session_state.setdefault("openai_model", os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
st.session_state.setdefault("openai_api_key", os.getenv("OPENAI_API_KEY", ""))
st.text_input("OPENAI_MODEL", key="openai_model")
st.text_input("OPENAI_API_KEY", type="password", key="openai_api_key")

# RAG params
st.subheader("RAG Defaults")
st.session_state.setdefault("rag_top_k_default", int(os.getenv("RAG_TOP_K_DEFAULT", "5")))
st.session_state.setdefault("temperature_default", float(os.getenv("TEMPERATURE_DEFAULT", "0.1")))
st.session_state.setdefault("seed_default", int(os.getenv("SEED_DEFAULT", "0")))
st.session_state["rag_top_k_default"] = st.slider(
    "top_k", 1, 10, st.session_state["rag_top_k_default"]
)
st.session_state["temperature_default"] = st.slider(
    "temperature", 0.0, 1.0, float(st.session_state["temperature_default"]), 0.1
)
st.session_state["seed_default"] = st.number_input(
    "seed", value=int(st.session_state["seed_default"]), step=1
)

# Translation mode toggle
st.subheader("Translation")
if "translation_mode" not in st.session_state:
    st.session_state["translation_mode"] = os.getenv("TRANSLATION_MODE", "llm")  # llm | none

mode_label = translate("ui.settings.translation_mode", lang)
mode = st.radio(
    mode_label,
    options=["llm", "none"],
    format_func=lambda v: translate("ui.settings.translation.llm", lang)
    if v == "llm"
    else translate("ui.settings.translation.none", lang),
    index=0 if st.session_state["translation_mode"] == "llm" else 1,
)
st.session_state["translation_mode"] = mode

def _read_env(path: str = ".env") -> Dict[str, str]:
    data: Dict[str, str] = {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                data[k.strip()] = v.strip()
    except FileNotFoundError:
        pass
    return data


def _write_env(updates: Dict[str, str], path: str = ".env") -> None:
    env = _read_env(path)
    env.update({k: v for k, v in updates.items() if v is not None})
    lines = [f"{k}={env[k]}\n" for k in sorted(env.keys())]
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(lines)


# Language default
st.subheader("Language")
default_lang = st.selectbox("Default language", ["en", "es"], key="lang")

col_save, col_reload = st.columns(2)
with col_save:
    if st.button("Save Settings"):
        updates = {
            "OPENAI_MODEL": st.session_state.get("openai_model", ""),
            "OPENAI_API_KEY": st.session_state.get("openai_api_key", ""),
            "RAG_TOP_K_DEFAULT": str(st.session_state.get("rag_top_k_default", 5)),
            "TEMPERATURE_DEFAULT": str(st.session_state.get("temperature_default", 0.1)),
            "SEED_DEFAULT": str(st.session_state.get("seed_default", 0)),
            "TRANSLATION_MODE": st.session_state.get("translation_mode", "llm"),
            "DEFAULT_LANGUAGE": default_lang,
        }
        _write_env(updates)
        # Refresh process env and session with new values
        load_dotenv(override=True)
        for k, v in updates.items():
            os.environ[k] = v
        st.success("Settings saved to .env")
with col_reload:
    if st.button("Reload from .env"):
        load_dotenv(override=True)
        st.session_state["openai_model"] = os.getenv("OPENAI_MODEL", st.session_state["openai_model"])
        st.session_state["openai_api_key"] = os.getenv("OPENAI_API_KEY", st.session_state["openai_api_key"])
        st.session_state["rag_top_k_default"] = int(os.getenv("RAG_TOP_K_DEFAULT", str(st.session_state["rag_top_k_default"])))
        st.session_state["temperature_default"] = float(os.getenv("TEMPERATURE_DEFAULT", str(st.session_state["temperature_default"])))
        st.session_state["seed_default"] = int(os.getenv("SEED_DEFAULT", str(st.session_state["seed_default"])))
        st.session_state["translation_mode"] = os.getenv("TRANSLATION_MODE", st.session_state["translation_mode"]) or "llm"
        st.success("Reloaded settings from .env")

st.caption("Settings are stored in memory for this session.")
