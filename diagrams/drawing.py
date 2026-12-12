"""The Diagram class and the style shared by every RMIA diagram."""
import html
import re
from pathlib import Path
from xml.sax.saxutils import quoteattr

from PIL import ImageFont

INK, BLUE, RED = "#161616", "#0f62fe", "#da1e28"
FONT = "fontFamily=IBM Plex Sans,Helvetica;fontSize=12;html=1;whiteSpace=wrap;rounded=0;"
KIND = {
    "box": FONT + f"fillColor=#ffffff;strokeColor={INK};fontColor={INK};",
    "accent": FONT + f"fillColor={BLUE};strokeColor=#0043ce;fontColor=#ffffff;",
    "soft": FONT + f"fillColor=#d0e2ff;strokeColor={BLUE};fontColor={INK};",
    "ext": FONT + f"fillColor=#e0e0e0;strokeColor=#6f6f6f;fontColor={INK};dashed=1;",
    "db": FONT + f"shape=cylinder3;boundedLbl=1;size=10;fillColor=#ffffff;strokeColor={INK};fontColor={INK};",
    "layer": FONT + f"fillColor=#f4f4f4;strokeColor=#8d8d8d;fontColor={INK};verticalAlign=top;align=right;spacingRight=10;spacingTop=4;fontStyle=1;fontSize=13;",
    "title": FONT + f"fillColor=none;strokeColor=none;fontColor={INK};fontSize=18;fontStyle=1;align=left;",
    "text": FONT + f"fillColor=none;strokeColor=none;fontColor={INK};align=left;verticalAlign=top;",
    "broker": FONT + f"fillColor=#f4f4f4;strokeColor=#8d8d8d;fontColor={INK};verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontStyle=1;",
    "topic": FONT + f"fillColor=#ffffff;strokeColor={BLUE};strokeWidth=2;fontColor={INK};",
}
EDGE = (f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;strokeColor={INK};strokeWidth=2;"
        f"fontFamily=IBM Plex Sans,Helvetica;fontSize=11;fontColor={INK};labelBackgroundColor=#ffffff;")

# A diagram is shown at the width of the text column, about 712 px, whatever its own width: its
# labels are enlarged so that body text reads at 12.5 px on screen, as far as each box allows.
# Without IBM Plex Sans installed, draw.io renders with Arial, whose metrics measure the labels.
COLUMN, SCREEN_PX = 712, 12.5
FONTS = {False: "arial.ttf", True: "arialbd.ttf"}


def _size_of(style):
    sizes = re.findall(r"fontSize=(\d+)", style)
    return int(sizes[-1]) if sizes else 12


def _with_size(style, size):
    return re.sub(r"fontSize=\d+;", "", style) + f"fontSize={size};"


def _fits(label, size, w, h, bold):
    """Whether the label, wrapped as draw.io wraps it, holds in a box of w by h at this size."""
    font = ImageFont.truetype(FONTS[bold], size)
    lines = 0
    for part in re.split(r"<br\s*/?>", label):
        line = ""
        for word in html.unescape(re.sub(r"<[^>]+>", "", part)).split() or [""]:
            trial = (line + " " + word).strip()
            if font.getlength(word) > w:
                return False
            if line and font.getlength(trial) > w:
                lines += 1
                line = word
            else:
                line = trial
        lines += 1
    return lines * size * 1.25 <= h


class Diagram:
    def __init__(self, name, title, w, h):
        self.name, self.w, self.h, self.cells, self.n, self.at = name, w, h, [], 0, {"1": (0, 0, 0, 0)}
        self.scale = SCREEN_PX / 12 * max(w, COLUMN) / COLUMN
        self.box("title", title, 20, 10, w - 40, 30, "title")

    def box(self, id, label, x, y, w, h, kind="box", parent="1"):
        px, py = self.at[parent][:2]
        self.at[id] = (px + x, py + y, w, h)
        style = KIND[kind]
        base = _size_of(style)
        size = max(base, round(base * self.scale))
        bold = "fontStyle=1" in style or "<b>" in label
        room_h = h - 4
        if kind in ("layer", "broker", "title"):
            room_h = 1.3 * size * (label.count("<br") + 1) if kind != "title" else h + 8
        while size > base and not _fits(label, size, w - 12, room_h, bold):
            size -= 1
        self.cells.append(
            f'<mxCell id="{id}" value={quoteattr(label)} style="{_with_size(style, size)}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')

    def broker(self, id, x, y, w, h, topics, label="Kafka cluster"):
        """A Kafka cluster holding named topics, the place where two components meet by events.

        `topics` lists (id, name) pairs, spread evenly from left to right, or (id, name, x, width)
        with x relative to the cluster. Edges go from the producer to a topic and from the topic
        to each consumer."""
        self.box(id, label, x, y, w, h, "broker")
        top = 14 + round(12 * self.scale * 1.3)
        th = max(24, h - top - 10)
        spread = [t for t in topics if len(t) == 2]
        slot = (w - 20) / max(1, len(spread))
        for i, t in enumerate(topics):
            tid, name = t[0], t[1]
            tx, tw = (t[2], t[3]) if len(t) == 4 else (10 + i * slot + 6, slot - 12)
            self.box(tid, f"topic <b>{name}</b>", tx, top, tw, th, "topic", parent=id)

    def _anchor(self, id, p):
        x, y, w, h = self.at[id]
        fx, fy = min(max((p[0] - x) / w, 0), 1), min(max((p[1] - y) / h, 0), 1)
        inside_x, inside_y = x < p[0] < x + w, y < p[1] < y + h
        if inside_x and not inside_y:
            side = "t" if p[1] <= y else "b"
        elif inside_y and not inside_x:
            side = "l" if p[0] <= x else "r"
        else:
            side = min([(abs(p[0] - x), "l"), (abs(p[0] - x - w), "r"), (abs(p[1] - y), "t"), (abs(p[1] - y - h), "b")])[1]
        return {"l": (0, fy), "r": (1, fy), "t": (fx, 0), "b": (fx, 1)}[side]

    def edge(self, a, b, label="", via=None, color=None, dashed=False, both=False, straight=False):
        """An edge from a to b; `via` lists absolute points it goes through, or only its two ends when `straight`."""
        self.n += 1
        style = _with_size(EDGE, min(15, round(11 * self.scale)))
        if via:
            ex, ey = self._anchor(a, via[0])
            nx, ny = self._anchor(b, via[-1])
            style += f"exitX={ex:.4f};exitY={ey:.4f};exitDx=0;exitDy=0;entryX={nx:.4f};entryY={ny:.4f};entryDx=0;entryDy=0;"
        if dashed:
            style += "dashed=1;"
        if both:
            style += "startArrow=block;startFill=1;"
        if color:
            style += f"strokeColor={color};fontColor={color};"
        points = "".join(f'<mxPoint x="{p[0]}" y="{p[1]}"/>' for p in ([] if straight else via or []))
        self.cells.append(
            f'<mxCell id="edge{self.n}" value={quoteattr(label)} style="{style}" edge="1" parent="1" source="{a}" target="{b}">'
            f'<mxGeometry relative="1" as="geometry">' + (f'<Array as="points">{points}</Array>' if points else "") + '</mxGeometry></mxCell>')

    def write(self):
        xml = (f'<mxfile host="app.diagrams.net"><diagram name={quoteattr(self.name)} id="{self.name}">'
               f'<mxGraphModel dx="{self.w}" dy="{self.h}" grid="0" page="0" pageWidth="{self.w}" pageHeight="{self.h}" '
               f'adaptiveColors="auto" background="#ffffff"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
               + "".join(self.cells) + '</root></mxGraphModel></diagram></mxfile>')
        Path(__file__).parent.joinpath(self.name + ".drawio").write_text(xml, encoding="utf-8", newline=chr(10))
