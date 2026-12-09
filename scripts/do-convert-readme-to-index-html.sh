#!/usr/bin/env python3

import subprocess
import threading
import time
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import markdown

project_dir = Path(__file__).resolve().parent.parent
readme_path = project_dir / "README.md"
output_dir = project_dir / "out"
output_path = output_dir / "index.html"

print(f"[INFO]: Create {output_path}")

output_dir.mkdir(parents=True, exist_ok=True)

markdown_text = readme_path.read_text(encoding="utf-8")
content_html = markdown.markdown(
    markdown_text,
    extensions=["fenced_code", "tables"],
)

html = f"""<!doctype html>
<html lang="de">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>README</title>
<link rel="stylesheet" href="../3rd_party/slopstrap/dist/slopstrap.css">
<script src="../3rd_party/slopstrap/dist/slopstrap.js" defer></script>
  </head>
  <body class="slop-body slop-grid-bg">
    <div class="slop-orb-layer" aria-hidden="true">
      <div class="slop-orb slop-orb-purple"></div>
      <div class="slop-orb slop-orb-cyan"></div>
    </div>

    <div class="slop-content-layer">
      <main class="container">
        {content_html}
      </main>
    </div>

  </body>
</html>
"""

output_path.write_text(html, encoding="utf-8")

print(f"[INFO]: Start server")

server = ThreadingHTTPServer(
    ("127.0.0.1", 8000),
    lambda *args, **kwargs: SimpleHTTPRequestHandler(
        *args, directory=str(project_dir), **kwargs
    ),
)

threading.Thread(target=server.serve_forever, daemon=True).start()

url = "http://127.0.0.1:8000/out/"

print(f"[INFO]: Open in firefox. Finish by pressing Ctrl + C.")


time.sleep(0.3)
subprocess.Popen(["firefox", url])

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    server.shutdown()
    print("\nFinished.")
