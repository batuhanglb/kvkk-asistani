"""Start the private Ollama instance if necessary, then the Streamlit app."""

import os
import subprocess
import sys
import threading
import time
import webbrowser

import requests

from hybridrag import CFG, INDEX, OPEN_BROWSER, ROOT, WEB_PORT


def live(url):
    try:
        return requests.get(url, timeout=1).ok
    except requests.RequestException:
        return False


def launch():
    url = f"http://127.0.0.1:{WEB_PORT}"
    health = url + "/_stcore/health"
    api = CFG["llm"]["url"].split("/api/")[0]
    env = os.environ | {
        "OLLAMA_MODELS": str(ROOT / "models/ollama"),
        "OLLAMA_HOST": api.split("//")[-1],
        "OLLAMA_NO_CLOUD": "1",
        "OLLAMA_NUM_PARALLEL": "1",
    }
    server = None
    if not (INDEX / "signature").exists():
        raise SystemExit("scripts/windows/INDEKSLE.cmd çalıştırın.")
    if not live(api + "/api/tags") and (ROOT / "models/runtime/ollama.exe").exists():
        (ROOT / "work").mkdir(exist_ok=True)
        with (ROOT / "work/ollama.log").open("ab") as log:
            server = subprocess.Popen(
                [str(ROOT / "models/runtime/ollama.exe"), "serve"],
                env=env,
                stdout=log,
                stderr=log,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
    if live(health):
        if OPEN_BROWSER:
            webbrowser.open(url)
        print(url)
        return

    def open_tab():
        for _ in range(60):
            if live(health):
                webbrowser.open(url)
                return
            time.sleep(0.5)

    print(url, flush=True)
    if OPEN_BROWSER:
        threading.Thread(target=open_tab, daemon=True).start()
    try:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                "app/streamlit_app.py",
                f"--server.port={WEB_PORT}",
            ],
            cwd=ROOT,
            check=True,
        )
    except KeyboardInterrupt:
        pass
    finally:
        if server and server.poll() is None:
            server.terminate()


if __name__ == "__main__":
    launch()
