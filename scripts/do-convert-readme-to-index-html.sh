#!/usr/bin/env python3

import os
import shutil
import subprocess
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import markdown

project_dir = Path(__file__).resolve().parent.parent
readme_path = project_dir / "README.md"
output_dir = project_dir / "out"
output_path = output_dir / "index.html"

print(f"[INFO]: Create {output_path}")

output_dir.mkdir(parents=True, exist_ok=True)

# Copy 3rd_party assets to out/ for local and S3
src_assets = project_dir / "3rd_party" / "slopstrap" / "dist"
dst_assets = output_dir / "assets"
if src_assets.exists():
    shutil.copytree(src_assets, dst_assets, dirs_exist_ok=True)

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
    <link rel="stylesheet" href="assets/slopstrap.css">
    <script src="assets/slopstrap.js" defer></script>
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
print("[GOOD]: Build finished.")
