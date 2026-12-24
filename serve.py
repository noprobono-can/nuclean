"""Start the NUCLEAN platform and the simulator static server."""
from __future__ import annotations

import os
import subprocess
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SIMULATOR_DIR = ROOT / "static" / "simulator"
SIMULATOR_PORT = int(os.environ.get("NUCLEAN_SIM_PORT", "8502"))
APP_PORT = int(os.environ.get("NUCLEAN_APP_PORT", "8501"))


class SimulatorHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SIMULATOR_DIR), **kwargs)

    def log_message(self, format, *args):
        return


def start_simulator_server() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", SIMULATOR_PORT), SimulatorHandler)
    server.serve_forever()


def main() -> int:
    thread = threading.Thread(target=start_simulator_server, daemon=True)
    thread.start()
    os.chdir(ROOT)
    env = os.environ.copy()
    env["NUCLEAN_SIM_PORT"] = str(SIMULATOR_PORT)
    return subprocess.call(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "app.py",
            "--server.port",
            str(APP_PORT),
            "--server.headless",
            "true",
        ],
        env=env,
    )


if __name__ == "__main__":
    raise SystemExit(main())
