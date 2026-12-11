#!/usr/bin/env python3
"""Takes screenshots of a built post so its charts and diagrams can be looked at
before publishing. Uses the installed Google Chrome (or Chromium) in headless mode.

Usage: python3 tools/screenshot_post.py SLUG
Prints the paths of two PNGs (desktop and phone width), written to the system
temporary folder, never into the project, so `git add -A` cannot pick them up.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    shutil.which("google-chrome") or "", shutil.which("chromium") or "",
]

if len(sys.argv) != 2:
    sys.exit(__doc__)
slug = sys.argv[1]
page = ROOT / "blog" / slug / "index.html"
if not page.exists():
    sys.exit(f"{page} not found: run python3 build.py first")
chrome = next((c for c in CANDIDATES if c and Path(c).exists()), None)
if not chrome:
    sys.exit("No Chrome or Chromium found; skip the screenshot and say so in the report")

out = Path(tempfile.gettempdir())
# Headless Chrome will not make a window narrower than about 500 px, so the phone
# view is the page inside a 390 px frame.
frame = out / f"aida-post-{slug}-phone-frame.html"
frame.write_text(f'<body style="margin:0"><iframe src="{page.as_uri()}" width="390" height="9000" '
                 'style="border:0;display:block"></iframe></body>', encoding="utf-8")
for name, size, url in (("desktop", "1280,5200", page.as_uri()), ("phone", "390,9000", frame.as_uri())):
    png = out / f"aida-post-{slug}-{name}.png"
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                    "--allow-file-access-from-files", f"--window-size={size}", f"--screenshot={png}",
                    "--virtual-time-budget=4000", url], check=True, capture_output=True, timeout=90)
    print(png)
