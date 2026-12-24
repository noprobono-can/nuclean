from __future__ import annotations

import socket
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import streamlit as st

from nuclean.auth import init_users
from nuclean.brand import page_icon
from nuclean.config import SIMULATOR_DIR, SIMULATOR_PORT, is_cloud
from nuclean.ui import render_login, render_main


class _SimulatorHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SIMULATOR_DIR), **kwargs)

    def log_message(self, format, *args):
        return


def _port_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.2)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def ensure_local_simulator() -> None:
    if is_cloud() or _port_open(SIMULATOR_PORT):
        return
    try:
        server = ThreadingHTTPServer(("127.0.0.1", SIMULATOR_PORT), _SimulatorHandler)
    except OSError:
        return
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()


def main() -> None:
    st.set_page_config(
        page_title="NUCLEAN · SMR bilgi platformu",
        page_icon=page_icon(),
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    if "lang" not in st.session_state:
        st.session_state["lang"] = "tr"
    init_users()
    ensure_local_simulator()
    if st.session_state.get("authenticated"):
        render_main()
    else:
        render_login()
