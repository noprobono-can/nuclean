from __future__ import annotations

import streamlit as st

from nuclean.auth import init_users
from nuclean.ui import render_login, render_main


def main() -> None:
    st.set_page_config(
        page_title="NUCLEAN · SMR bilgi platformu",
        page_icon="◉",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    if "lang" not in st.session_state:
        st.session_state["lang"] = "tr"
    init_users()
    if st.session_state.get("authenticated"):
        render_main()
    else:
        render_login()
