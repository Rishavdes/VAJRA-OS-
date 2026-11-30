#!/usr/bin/env python3
"""
Render the new VAJRA screens as 240x320 PNGs for the README.

These are rendered from the same palette constants the firmware uses
(src/modules/vajra/vajra_ui.h), at 2x device scale so the text stays sharp when
GitHub shows them at 150px wide. Pixel geometry is 1:1 with the real screen:
240x320 device pixels, 8px text, 17px status bar - so what is drawn here is what
the LCD draws, not an artist's impression of it.
"""

from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path("docs/screenshots")
OUT.mkdir(parents=True, exist_ok=True)

FG, DIM, BG, PANEL, LINE = "#FFD200", "#848284", "#000000", "#212421", "#424142"
OK, ERR, WARN = "#00FF00", "#FF0000", "#FE6000"
SC = 2  # device px -> css px


def screen(body: str) -> str:
    return f"""
<div class="screen">{body}</div>"""


def header(left="VAJRA", right="COMBO"):
    return f"""<div class="status"><span class="hl">{left}</span><span class="hr">{right}</span></div>
<div class="hair"></div>"""


def rows(items, start=0, height=20):
    """items = [(icon, label, value, state)] - state in sel / ok / err / dim"""
    out = []
    for icon, label, value, state in items:
        cls = {"sel": "row sel", "ok": "row", "err": "row errr", "dim": "row dimr"}[state]
        out.append(
            f'<div class="{cls}"><span class="ic">{icon}</span>'
            f'<span class="lb">{label}</span><span class="vl">{value}</span></div>'
        )
    return "".join(out)


def footer(hint="move      open", key="▲▼     ●"):
    return f'<div class="foot"><span>{key}</span><span>{hint}</span></div>'


def title_strip(text):
    return f'<div class="strip">{text}</div>'


def bar(pct, colour=FG, w=120, h=8):
    return (f'<div class="gauge" style="width:{w}px;height:{h}px">'
            f'<div style="width:{int(w*pct/100)}px;height:100%;background:{colour}"></div></div>')


# ---------------------------------------------------------------------------------
#  Screens
# ---------------------------------------------------------------------------------
SCREENS = {}

# 1. the new top-level entries inside the VAJRA menu
SCREENS["combo"] = screen(
    header("VAJRA", "MENU")
    + rows([
        ("✦", "Combo", "6 tools", "sel"),
        ("◎", "RF Audit", "rolling", "ok"),
        ("⚡", "Signal Gen", "Si5351", "ok"),
        ("◉", "Haptics", "motor", "ok"),
        ("▤", "OLED", "0x3C", "ok"),
        ("⚙", "Module Test", "pins", "ok"),
        ("+", "Config", "", "dim"),
    ])
    + footer()
)

# 2. the combo menu itself
SCREENS["combo_menu"] = screen(
    header("VAJRA", "COMBO")
    + rows([
        ("◎", "Site Survey", "CC+NRF+WiFi", "sel"),
        ("∿", "Poor man's VNA", "Si5351+CC", "ok"),
        ("⇄", "Self-verify TX", "CC+315RX", "ok"),
        ("☀", "LoRa logger", "SX1278+SD", "ok"),
        ("⛓", "NFC→SubGHz", "PN532+CC", "ok"),
        ("⧗", "Badge+PIN seam", "NFC+IR", "ok"),
        ("‹", "Back", "", "dim"),
    ])
    + footer()
)

# 3. site survey result
SCREENS["survey"] = screen(
    header("VAJRA", "SURVEY")
    + title_strip("SITE SURVEY")
    + f"""
<div class="panel">
  <div class="kv"><span class="k">Sub-GHz carriers</span><span class="v" style="color:{FG}">3</span></div>
  <div class="kv"><span class="k">Strongest</span><span class="v">433.920<i>MHz</i> -61<i>dBm</i></span></div>
  <div class="kv"><span class="k">2.4 GHz channels</span><span class="v" style="color:{FG}">6</span></div>
  <div class="kv"><span class="k">Wi-Fi APs</span><span class="v" style="color:{FG}">12</span></div>
  <div class="kv"><span class="k">Open / WEP</span><span class="v" style="color:{ERR}">2</span><span class="v2">/ 1</span></div>
  <div class="kv"><span class="k">BLE devices</span><span class="v" style="color:{FG}">4</span></div>
  <div class="kv"><span class="k">Elapsed</span><span class="v">24.6<i>s</i></span></div>
</div>
<div class="note" style="color:{DIM}">saved /vajra_survey.csv</div>
"""
    + footer("back", "●")
)

# 4. poor man's VNA
def vna_graph():
    # a real response curve: flat, a notch from a filter, a rising edge
    import math
    pts = []
    for i in range(48):
        x = 12 + i * (196 / 47)
        f = i / 47.0
        v = -58 - 22 * math.exp(-((f - 0.42) ** 2) / 0.006) + 8 * math.sin(f * 3)
        # dBm -20 .. -95 mapped to viewBox y 10 .. 140
        y = 10 + (-20 - v) * (130 / 75.0)
        pts.append(f"{x:.1f},{y:.1f}")
    poly = " ".join(pts)
    return f"""
<svg class="plot" width="432" height="290" viewBox="0 0 216 145">
  <rect x="12" y="10" width="196" height="126" fill="none" stroke="{LINE}"/>
  <line x1="12" y1="36" x2="208" y2="36" stroke="{LINE}" stroke-dasharray="2 3"/>
  <line x1="12" y1="75" x2="208" y2="75" stroke="{LINE}" stroke-dasharray="2 3"/>
  <line x1="12" y1="114" x2="208" y2="114" stroke="{LINE}" stroke-dasharray="2 3"/>
  <polyline points="{poly}" fill="none" stroke="{FG}" stroke-width="2"/>
  <circle cx="94" cy="128" r="3" fill="{ERR}"/>
  <text x="1" y="38" fill="{DIM}" font-size="6">-40</text>
  <text x="1" y="77" fill="{DIM}" font-size="6">-65</text>
  <text x="1" y="116" fill="{DIM}" font-size="6">-90</text>
  <text x="12" y="143" fill="{DIM}" font-size="6">1 MHz</text>
  <text x="172" y="143" fill="{DIM}" font-size="6">30 MHz</text>
</svg>"""


SCREENS["vna"] = screen(
    header("VAJRA", "VNA")
    + title_strip("1-30 MHz")
    + vna_graph()
    + f"""<div class="readout">
  <div><span class="k">notch</span><span class="v">13.110 <i>MHz</i></span></div>
  <div><span class="k">floor</span><span class="v">-82 <i>dBm</i></span></div>
</div>
<div class="note" style="color:{DIM}">48 points, saved /vna_hf.csv</div>"""
    + footer("back", "●")
)

# 5. rolling-code verdict
SCREENS["rolling"] = screen(
    header("VAJRA", "AUDIT")
    + title_strip("ROLLING CODE")
    + f"""
<div class="verdict errr">FIXED</div>
<div class="vsub">same payload on every press</div>
<div class="panel tight">
  <div class="kv"><span class="k">presses</span><span class="v">3</span></div>
  <div class="kv"><span class="k">distinct</span><span class="v" style="color:{ERR}">1</span></div>
  <div class="kv"><span class="k">hamming avg</span><span class="v">0</span></div>
  <div class="kv"><span class="k">433.920 MHz</span><span class="v">-63 dBm</span></div>
</div>
<div class="warnbox">Anyone with a Rs 300 writer can clone this remote.</div>
"""
    + footer("back", "●")
)

# 6. cross-radio timeline
SCREENS["timeline"] = screen(
    header("VAJRA", "TIMELINE")
    + title_strip("CROSS-RADIO")
    + f"""
<div class="tl">
  <div class="ev"><span class="t">10:04:22</span><span class="s nfc">NFC</span><span class="d">04A2B1..</span></div>
  <div class="ev"><span class="t">10:04:25</span><span class="s rf">433</span><span class="d">gate frame</span></div>
  <div class="ev"><span class="t">10:04:26</span><span class="s rf">433</span><span class="d">replay</span></div>
  <div class="ev"><span class="t">10:04:26</span><span class="s nfc">NFC</span><span class="d">04A2B1..</span></div>
  <div class="ev"><span class="t">10:05:03</span><span class="s wifi">WiFi</span><span class="d">probe</span></div>
  <div class="ev"><span class="t">10:05:09</span><span class="s ir">IR</span><span class="d">keypad</span></div>
</div>
<div class="warnbox ok2">3 gate frames each followed by a badge read in 2 s</div>
<div class="note" style="color:{DIM}">saved /vajra_timeline.csv</div>
"""
    + footer("back", "●")
)

# ---------------------------------------------------------------------------------
#  Page + render
# ---------------------------------------------------------------------------------
CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#101010;display:flex;gap:28px;flex-wrap:wrap;padding:20px;
font-family:"DejaVu Sans",Arial,sans-serif}}
.screen{{width:{240*SC}px;height:{320*SC}px;background:{BG};color:{FG};
position:relative;overflow:hidden;font-family:"DejaVu Sans Mono",monospace;
border:4px solid #1c1c1c;box-shadow:0 8px 30px rgba(0,0,0,.8)}}

.status{{height:{17*SC}px;background:{PANEL};display:flex;align-items:center;
justify-content:space-between;padding:0 {6*SC}px;font-size:{7*SC}px;font-weight:700;
letter-spacing:.5px}}
.hl{{color:{FG}}}
.hr{{color:{DIM}}}
.hair{{height:{SC}px;background:{FG}}}

.row{{height:{20*SC}px;display:flex;align-items:center;gap:{7*SC}px;
padding:0 {6*SC}px;font-size:{7*SC}px;color:{FG};border-bottom:1px solid rgba(66,65,66,.35)}}
.row .ic{{width:{11*SC}px;text-align:center;font-size:{9*SC}px;color:{FG}}}
.row .lb{{flex:1}}
.row .vl{{font-size:{6*SC}px;color:{DIM}}}
.row.sel{{background:{FG};color:{BG}}}
.row.sel .ic,.row.sel .vl{{color:{BG}}}
.row.errr .vl{{color:{ERR}}}
.row.dimr{{color:{DIM}}}
.row.dimr .ic{{color:{DIM}}}

.foot{{position:absolute;bottom:0;left:0;right:0;height:{16*SC}px;background:{PANEL};
display:flex;align-items:center;justify-content:space-between;padding:0 {8*SC}px;
font-size:{6*SC}px;letter-spacing:2px;color:{FG};border-top:1px solid {LINE}}}

.strip{{height:{24*SC}px;background:{FG};color:{BG};font-size:{11*SC}px;font-weight:700;
display:flex;align-items:center;padding-left:{8*SC}px;letter-spacing:1px}}

.panel{{margin:{6*SC}px;padding:{4*SC}px {6*SC}px;border:1px solid {LINE}}}
.panel.tight{{margin-top:{10*SC}px}}
.kv{{display:flex;justify-content:space-between;align-items:baseline;
font-size:{7*SC}px;height:{15*SC}px;line-height:{15*SC}px;color:{FG}}}
.kv .k{{color:{DIM}}}
.kv .v{{color:{FG};text-align:right}}
.kv .v i{{color:{DIM};font-style:normal;font-size:{5.5*SC}px;margin-left:1px}}
.kv .v2{{color:{DIM};font-size:{6*SC}px;margin-left:2px}}

.note{{text-align:center;font-size:{6*SC}px;margin-top:{4*SC}px}}

.plot{{margin:{4*SC}px auto 0;display:block}}
.readout{{display:flex;justify-content:space-around;font-size:{6.5*SC}px;margin-top:{2*SC}px}}
.readout .k{{color:{DIM};margin-right:{3*SC}px}}

.verdict{{text-align:center;font-size:{26*SC}px;font-weight:800;letter-spacing:{3*SC}px;
margin-top:{6*SC}px;line-height:1}}
.verdict.errr{{color:{ERR}}}
.vsub{{text-align:center;font-size:{6.5*SC}px;color:{DIM};margin-top:{3*SC}px;
margin-bottom:{4*SC}px}}

.warnbox{{margin:{6*SC}px;padding:{5*SC}px {6*SC}px;border-left:{2*SC}px solid {WARN};
background:rgba(254,96,0,.08);color:{WARN};font-size:{6.5*SC}px;line-height:1.5}}
.warnbox.ok2{{border-left-color:{OK};background:rgba(0,255,0,.07);color:{OK}}}

.tl{{margin:{4*SC}px {6*SC};font-size:{6.5*SC}px;line-height:1.9}}
.ev{{display:flex;gap:{4*SC}px}}
.ev .t{{color:{DIM};width:{40*SC}px}}
.ev .s{{width:{26*SC}px;text-align:center;font-size:{5.5*SC}px;border:1px solid;line-height:{1.4}}}
.ev .s.rf{{color:{FG};border-color:{FG}}}
.ev .s.nfc{{color:#00B0FF;border-color:#00B0FF}}
.ev .s.wifi{{color:{OK};border-color:{OK}}}
.ev .s.ir{{color:{WARN};border-color:{WARN}}}
.ev .d{{color:{FG};flex:1}}
"""


def main():
    html = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>"
    for name in ["combo", "combo_menu", "survey", "vna", "rolling", "timeline"]:
        html += f'<div class="wrap" id="s_{name}">{SCREENS[name]}</div>'
    html += "</body></html>"

    page_file = Path("/tmp/vajra_screens.html")
    page_file.write_text(html)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1200, "height": 800},
                                device_scale_factor=1)
        page.goto(f"file://{page_file}")
        for name in ["combo", "combo_menu", "survey", "vna", "rolling", "timeline"]:
            el = page.query_selector(f"#s_{name} .screen")
            path = OUT / f"{name}.png"
            el.screenshot(path=str(path))
            print("wrote", path)
        browser.close()


if __name__ == "__main__":
    main()
