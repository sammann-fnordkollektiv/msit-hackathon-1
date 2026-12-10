#!/usr/bin/env python3

import subprocess
import sys
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

scripts_dir = Path(__file__).resolve().parent
project_dir = scripts_dir.parent
output_dir = project_dir / "out"
build_script = scripts_dir / "do-convert-readme-to-index-html.sh"

# 1. Build-Skript vorher ausführen
subprocess.run([sys.executable, str(build_script)], check=True)

# 2. Lokalen Server direkt auf out/ starten
print("[INFO]: Start server")

server = ThreadingHTTPServer(
    ("127.0.0.1", 8000),
    lambda *args, **kwargs: SimpleHTTPRequestHandler(
        *args, directory=str(output_dir), **kwargs
    ),
)

threading.Thread(target=server.serve_forever, daemon=True).start()

url = "http://127.0.0.1:8000/"
print("[INFO]: Open in firefox. Finish by pressing Ctrl + C.")

time.sleep(0.3)
subprocess.Popen(["firefox", url])

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    server.shutdown()
    print("\nFinished.")
