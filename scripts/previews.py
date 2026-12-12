"""Draws the link preview of each section (1200 x 630) into static/img/previews/, with Edge headless.
Usage: python scripts/previews.py"""
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static" / "img" / "previews"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
INK, BLUE, MUTE = "#161616", "#0f62fe", "#8d8d8d"

TILE = f'fill="#ffffff" stroke="{INK}" stroke-width="2" stroke-linejoin="round"'
LINE = f'fill="none" stroke="{INK}" stroke-width="2"'
ACCENT = f'fill="none" stroke="{BLUE}" stroke-width="2"'
DASH = f'fill="none" stroke="{BLUE}" stroke-width="2" stroke-dasharray="4 4"'
NODE = f'fill="{BLUE}"'


def arrow(x1, y, x2, style=ACCENT):
    return f'<path {style} d="M{x1} {y}H{x2}M{x2 - 8} {y - 6}l8 6l-8 6"/>'


def cylinder(cx, top, rx, h, style=TILE):
    return (f'<path {style} d="M{cx - rx} {top}v{h}a{rx} 8 0 0 0 {2 * rx} 0v-{h}"/>'
            f'<ellipse {style} cx="{cx}" cy="{top}" rx="{rx}" ry="8"/>')


def doc(x, y):
    return (f'<path {TILE} d="M{x} {y}h40l14 14v56h-54z"/><path {LINE} d="M{x + 40} {y}v14h14"/>'
            f'<path {LINE} d="M{x + 10} {y + 30}h32M{x + 10} {y + 42}h24M{x + 10} {y + 54}h32"/>')


DRAWINGS = {
    "home": None,
    "model": (
        f'<rect {TILE} x="20" y="28" width="160" height="30"/><rect {NODE} x="20" y="76" width="160" height="30"/>'
        f'<rect {TILE} x="20" y="124" width="160" height="30"/><rect {TILE} x="212" y="28" width="28" height="126"/>'
        + "".join(f'<path {DASH} d="M180 {y}H212"/>' for y in (43, 91, 139))),
    "principles": (
        "".join(f'<rect {NODE if (c, r) == (1, 1) else TILE} x="{20 + c * 50}" y="{36 + r * 56}" width="38" height="38"/>'
                for c in range(3) for r in range(2))
        + f'<circle {ACCENT} cx="208" cy="80" r="26"/><path {ACCENT} d="M226 98l20 20"/>'
        f'<path fill="none" stroke="{BLUE}" stroke-width="2" d="M196 80l8 9l16-18"/>'),
    "patterns": (
        f'<circle {TILE} cx="22" cy="80" r="8"/><path {TILE} d="M10 106a12 12 0 0 1 24 0z"/>'
        f'<rect {TILE} x="48" y="74" width="46" height="34"/><rect {NODE} x="114" y="74" width="46" height="34"/>'
        f'<rect {TILE} x="180" y="74" width="46" height="34"/>'
        + arrow(34, 91, 48) + arrow(94, 91, 114) + arrow(160, 91, 180)
        + cylinder(244, 80, 12, 24) + f'<path {LINE} d="M226 91h6"/>'),
    "case-studies": (
        f'<rect {TILE} x="20" y="40" width="96" height="96"/><rect fill="{INK}" x="20" y="40" width="96" height="16"/>'
        + "".join(f'<rect {NODE if (r, c) == (1, 2) else TILE} x="{30 + c * 20}" y="{66 + r * 20}" width="14" height="12"/>'
                  for r in range(3) for c in range(4))
        + arrow(128, 88, 152) + doc(160, 56) + doc(196, 70)),
    "reference-implementation": (
        f'<rect {TILE} x="10" y="70" width="34" height="40"/>'
        f'<rect fill="none" stroke="{MUTE}" stroke-width="2" stroke-dasharray="4 4" x="58" y="34" width="140" height="112"/>'
        f'<rect {TILE} x="70" y="50" width="36" height="28"/><rect {NODE} x="120" y="50" width="36" height="28"/>'
        f'<rect {TILE} x="170" y="50" width="20" height="28"/><rect fill="#d0e2ff" stroke="{BLUE}" stroke-width="2" x="70" y="104" width="120" height="24"/>'
        + arrow(44, 64, 70, LINE) + arrow(106, 64, 120) + arrow(156, 64, 170) + arrow(198, 64, 214, LINE)
        + cylinder(234, 54, 16, 26)),
    "ai-and-agents": (
        f'<rect {NODE} x="10" y="70" width="46" height="40"/>'
        f'<rect {TILE} x="92" y="24" width="64" height="30"/><rect {TILE} x="92" y="75" width="64" height="30"/>'
        f'<rect {TILE} x="92" y="126" width="64" height="30"/>'
        f'<path {ACCENT} d="M56 90H74V39H92M84 33l8 6l-8 6"/><path {LINE} d="M124 54V75M124 105V126M156 141H200"/>'
        + cylinder(222, 124, 20, 30)
        + f'<path fill="none" stroke="{MUTE}" stroke-width="2" stroke-dasharray="4 4" d="M33 110V172H222V166"/>'),
    "naming": (
        f'<rect {NODE} x="10" y="40" width="50" height="34"/><rect {TILE} x="70" y="40" width="56" height="34"/>'
        f'<rect {TILE} x="136" y="40" width="56" height="34"/><rect fill="#d0e2ff" stroke="{BLUE}" stroke-width="2" x="202" y="40" width="46" height="34"/>'
        f'<path {LINE} d="M10 96h50M70 96h56M136 96h56M202 96h46"/>'
        f'<path {ACCENT} d="M35 74V130H225V74"/>'),
    "field-notes": (
        f'<rect {TILE} x="40" y="20" width="130" height="140"/><path {LINE} d="M58 20v140"/>'
        f'<path {LINE} d="M72 50h80M72 72h64M72 94h76M72 116h52"/>'
        f'<path fill="{BLUE}" d="M188 140l40-90l10 5l-40 90z"/>'),
    "contributing": (
        f'<path {ACCENT} d="M20 120H240"/><path {DASH} d="M70 120V60H190V120"/>'
        + "".join(f'<circle fill="#ffffff" stroke="{BLUE}" stroke-width="2" cx="{x}" cy="120" r="9"/>' for x in (20, 70, 190, 240))
        + "".join(f'<circle {NODE} cx="{x}" cy="60" r="9"/>' for x in (110, 150))),
}

TITLES = {
    "home": ("The open reference model for integration architecture", "Roles, principles, patterns, case studies and a reference implementation"),
    "model": ("The Model", "Roles, vocabulary, chain anatomy and the rules that divide components"),
    "principles": ("Principles", "Twenty-nine principles in six families, each with its rationale and its verification"),
    "patterns": ("Integration Patterns", "Context, forces, solution and the principles each pattern applies"),
    "naming": ("Naming Conventions", "Entries, flows, connectors, Kafka topics, chain codes and projects, named the same way everywhere"),
    "case-studies": ("Case Studies", "The model applied to real chains, step by step, with the governance applied"),
    "reference-implementation": ("Reference Implementation", "Apache Camel, Apache Kafka, Kubernetes, a service mesh and an API gateway"),
    "ai-and-agents": ("AI and Agents", "Where an agent fits in the model, and how each principle reads for agents"),
    "field-notes": ("Field Notes", "Lessons from applying the model, and what they change in it"),
    "contributing": ("Contributing", "How to propose a change, and the style every page follows"),
}

PAGE = """<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600&display=swap" rel="stylesheet">
<style>
html,body{{margin:0;width:1200px;height:630px;background:#fff;font-family:'IBM Plex Sans',Arial,sans-serif;color:{ink}}}
.page{{position:relative;width:1200px;height:630px;box-sizing:border-box;padding:64px 72px}}
.brand{{display:flex;align-items:center;gap:20px;font-size:26px;color:#525252}}
.brand img{{height:40px}}
.rule{{width:72px;height:6px;background:{blue};margin:72px 0 28px}}
h1{{font-size:{size}px;line-height:1.1;font-weight:600;margin:0;max-width:{width}px}}
p{{font-size:28px;line-height:1.35;color:#525252;margin:24px 0 0;max-width:{width}px}}
.art{{position:absolute;right:72px;top:150px;width:{artw}px;height:330px}}
.art svg,.art img{{width:100%;height:100%}}
.foot{{position:absolute;left:72px;right:72px;bottom:48px;border-top:2px solid {ink};padding-top:18px;font-size:22px;display:flex;justify-content:space-between}}
</style></head><body><div class="page">
<div class="brand"><img src="{logo}" alt=""><span>Reference Model for Integration Architecture</span></div>
<div class="rule"></div><h1>{title}</h1><p>{subtitle}</p>
<div class="art">{art}</div>
<div class="foot"><span>model.rmia.io</span><span>Open model · CC BY 4.0</span></div>
</div></body></html>"""

OUT.mkdir(parents=True, exist_ok=True)
logo = (ROOT / "static" / "img" / "logo.svg").as_uri()
with tempfile.TemporaryDirectory() as tmp:
    for name, drawing in DRAWINGS.items():
        title, subtitle = TITLES[name]
        if drawing is None:
            art = f'<img src="{(ROOT / "static" / "img" / "illustrations" / "crossing-the-roles.svg").as_uri()}" alt="">'
        else:
            art = f'<svg viewBox="0 0 260 180" xmlns="http://www.w3.org/2000/svg">{drawing}</svg>'
        html = PAGE.format(ink=INK, blue=BLUE, logo=logo, title=title, subtitle=subtitle, art=art,
                           size=56 if name == "home" else 72, width=560 if name == "home" else 600, artw=440)
        page = Path(tmp) / f"{name}.html"
        page.write_text(html, encoding="utf-8")
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=6000",
                        f"--screenshot={OUT / (name + '.png')}", "--window-size=1200,630", page.as_uri()],
                       check=True, capture_output=True)
        print("wrote", name)
