#!/usr/bin/env python3
"""render_svg.py  <in.svg> <out.png> [width]"""
import sys, pathlib
from playwright.sync_api import sync_playwright

src, dst = sys.argv[1], sys.argv[2]
w = int(sys.argv[3]) if len(sys.argv) > 3 else 1500
svg = pathlib.Path(src).read_text()
html = f"<!doctype html><html><body style='margin:0;background:#f7f5f0'>{svg}</body></html>"
pathlib.Path("/tmp/_r.html").write_text(html)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": w, "height": 1200}, device_scale_factor=1)
    pg.goto("file:///tmp/_r.html")
    pg.wait_for_timeout(1200)
    pg.locator("svg").first.screenshot(path=dst, timeout=180000)
    b.close()
print("png:", dst)
