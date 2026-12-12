"""Writes the Yam illustrations of RMIA. Usage: python build.py <output dir>"""
import sys
from pathlib import Path

OUT = Path(sys.argv[1])
INK, BLUE, MUTE = "#161616", "#0f62fe", "#8d8d8d"
W, H, G = 720, 240, 200

TAIL = f'<path d="M16 36H11V44" fill="none" stroke="{INK}" stroke-width="2"/>'
EYE = f'<rect x="79" y="13" width="3" height="3" fill="{INK}"/>'
LOAD = f'<rect x="36" y="22" width="8" height="8" fill="{BLUE}"/>'
BODY = {
    "walking": "M16 32H22V20H34V32H46V20H58V32H64V10H66V6H70V10H86V20H74V48H72V64H66V48H62V58H56V48H34V64H28V48H24V58H18V48H16Z",
    "standing": "M16 32H22V20H34V32H46V20H58V32H64V10H66V6H70V10H86V20H74V48H72V64H66V48H62V64H56V48H34V64H28V48H24V64H18V48H16Z",
    "resting": "M16 32H22V20H34V32H46V20H58V32H64V10H66V6H70V10H86V20H74V48H16Z",
}


def yam(x, pose="walking", load=LOAD, ground=G):
    """Yam with its left edge near x, feet on the ground line. `load` replaces the blue square (local coordinates)."""
    body = f'<path d="{BODY[pose]}" fill="#ffffff" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
    inner = TAIL + body + EYE + (load or "")
    if pose == "resting":
        inner = f'<g transform="translate(0 16)">{inner}</g>'
    return f'<g transform="translate({x - 8} {ground - 64})">{inner}</g>'


def ink(d):
    return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="2"/>'


def tile(d):
    return f'<path d="{d}" fill="#ffffff" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'


def mute(d, dashed=True):
    dash = ' stroke-dasharray="4 4"' if dashed else ""
    return f'<path d="{d}" fill="none" stroke="{MUTE}" stroke-width="2"{dash}/>'


def accent(d, dashed=False):
    dash = ' stroke-dasharray="4 4"' if dashed else ""
    return f'<path d="{d}" fill="none" stroke="{BLUE}" stroke-width="2"{dash}/>'


def sq(x, y, s=8, color=INK):
    return f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{color}"/>'


def gate(x, top=104, w=96, pillar=16, ground=G):
    return tile(f"M{x} {ground}V{top}H{x + w}V{ground}H{x + w - pillar}V{top + pillar}H{x + pillar}V{ground}Z")


def cylinder(cx, top, rx=20, h=28):
    return (f'<path d="M{cx - rx} {top}v{h}a{rx} 6 0 0 0 {2 * rx} 0v-{h}" fill="#ffffff" stroke="{INK}" stroke-width="2"/>'
            f'<ellipse cx="{cx}" cy="{top}" rx="{rx}" ry="6" fill="#ffffff" stroke="{INK}" stroke-width="2"/>'
            f'<path d="M{cx - rx} {top + 14}a{rx} 6 0 0 0 {2 * rx} 0" fill="none" stroke="{INK}" stroke-width="2"/>')


def person(cx, ground=G, color=INK):
    return (f'<circle cx="{cx}" cy="{ground - 34}" r="8" fill="#ffffff" stroke="{color}" stroke-width="2"/>'
            f'<path d="M{cx - 14} {ground}a14 14 0 0 1 28 0z" fill="#ffffff" stroke="{color}" stroke-width="2" stroke-linejoin="round"/>')


def post(x, ground=G, h=56, fill=INK):
    """A small tile on a pole: a consumer, an owner or a marker."""
    return ink(f"M{x + 16} {ground}V{ground - h + 32}") + tile(f"M{x} {ground - h}h32v32h-32z") + sq(x + 12, ground - h + 12, 8, fill)


def palm(x, ground=G):
    top = ground - 104
    return ink(f"M{x} {ground}V{top}"
               f"M{x} {top}H{x - 16}V{top + 8}H{x - 32}V{top + 16}H{x - 48}V{top + 32}"
               f"M{x} {top}H{x + 16}V{top + 8}H{x + 32}V{top + 16}H{x + 48}V{top + 32}"
               f"M{x} {top - 12}H{x - 24}V{top - 4}M{x} {top - 12}H{x + 24}V{top - 4}"
               f"M{x - 8} {ground - 32}H{x}M{x} {ground - 56}H{x + 8}")


def svg(name, label, body, ground=True):
    base = ink(f"M24 {G}H696") if ground else ""
    text = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">'
            f'<rect width="{W}" height="{H}" fill="#ffffff"/>{base}{body}</svg>\n')
    OUT.joinpath(name + ".svg").write_text(text, encoding="utf-8", newline="\n")


# 1. A3: one gate into the walled system, the other path is closed
svg("one-door-per-system", "Yam enters a walled system through its single gate; another path ends at the wall",
    mute("M72 72H468") + sq(64, 68, 8, MUTE) + ink("M476 56V88")
    + tile(f"M488 {G}V40H696V{G}") + gate(392) + cylinder(612, 150) + sq(520, 56) + sq(536, 56) + sq(552, 56)
    + accent("M316 168H372M362 160l10 8l-10 8") + yam(232))

# 2. C2, C3: a caravan of complete loads, consumers at their posts
svg("caravan-of-events", "A caravan of three Yams, each carrying a complete load, walks past consumers waiting at their own posts",
    "".join(yam(x) for x in (48, 168, 288))
    + accent("M384 168H424M414 160l10 8l-10 8")
    + "".join(post(x, h=h) + mute(f"M{x + 16} {G - h - 8}V{G - h - 32}H{x - 24}") for x, h in ((480, 56), (560, 88), (640, 56))))

# 3. E5: a wait with an owner and a deadline
svg("waiting-at-the-oasis", "Yam rests at an oasis beside a clock that marks the deadline and the post of the owner of the wait",
    palm(120) + ink("M56 212H184M80 224H160") + yam(248, "resting")
    + ink(f"M444 {G}V128") + tile("M416 72h56v56h-56z") + accent("M444 100V84M444 100H456")
    + sq(440, 76, 8) + sq(440, 116, 8) + sq(420, 96, 8) + sq(460, 96, 8)
    + person(580) + ink(f"M620 {G}V112") + tile("M620 112h40v24h-40z") + sq(628, 120))

# 4. F1, F4: declared routes on the map, an undeclared track beside it
svg("the-declared-map", "Yam walks a route drawn on a map; a dashed track outside the map is not declared",
    tile("M40 32H440V176H40Z") + ink("M72 64H200V112H328V80H408M200 112V144H120") + sq(68, 60) + sq(404, 76) + sq(116, 140)
    + accent("M328 64v32M312 80h32") + mute("M456 104H520V56H600V136H680") + sq(676, 132, 8, MUTE)
    + yam(520), )

# 5. field notes: Yam by the campfire, a notebook open
svg("field-notes-campfire", "Yam rests beside a campfire, next to an open notebook",
    yam(168, "resting")
    + tile(f"M324 {G - 8}H388V{G}H324Z") + tile(f"M340 {G - 8}V172H348V156H356V140H364V160H372V{G - 8}Z")
    + tile("M448 144H504V192H448Z") + tile("M504 144H560V192H504Z") + ink("M460 158H492M460 170H484M516 158H548") + accent("M516 170H540")
    + sq(96, 48, 4, MUTE) + sq(240, 32, 4, MUTE) + sq(420, 56, 4, MUTE) + sq(600, 40, 4, MUTE) + sq(328, 80, 4, MUTE))

# 6. D: the trigger sets Yam walking, a second marker watches for its absence
svg("the-trigger-bell", "A bell at the entry gate sets Yam walking; a second marker, with a clock, watches for the bell that does not ring",
    ink(f"M88 {G}V72H136") + tile("M120 88H152V120H120Z") + ink("M136 72V88M136 120V128") + sq(132, 128, 8, BLUE)
    + accent("M168 96H184M168 112H180") + gate(232) + yam(360, load=None)
    + ink(f"M580 {G}V120") + tile("M552 64h56v56h-56z") + ink("M580 92V76M580 92H592") + mute("M624 76H648M624 92H656M624 108H648"))

# 7. A1, A2: the load changes shape at the border, and again at the system
round_load = f'<circle cx="40" cy="26" r="5" fill="#ffffff" stroke="{INK}" stroke-width="2"/>'
svg("two-translations", "Yam's load arrives round at the entry gate, crosses the estate as the same blue square, and changes shape again at the connector gate",
    yam(40, load=round_load) + gate(144) + yam(312) + gate(456)
    + tile("M580 164l10-16l10 16z") + cylinder(652, 150)
    + mute("M264 168H296M424 168H448") + mute("M560 168H572"))

# 8. AI: the agent hands its request over at the entry gate
svg("agent-at-the-gate", "A robot-like traveller hands a request to the entry gate, where Yam takes it; the traveller does not pass the wall",
    tile("M72 112H104V136H72Z") + sq(80, 120, 4) + sq(92, 120, 4) + ink("M88 112V100M84 100H92") + tile(f"M64 144H112V184H64Z")
    + ink(f"M76 184V{G}M100 184V{G}M112 156H132") + tile("M132 148H148V164H132Z")
    + accent("M160 156H208M198 148l10 8l-10 8")
    + gate(224) + tile(f"M320 {G}V56H336V{G}") + mute("M88 72H296") + ink("M304 56V88")
    + yam(376) + mute("M472 168H520") + gate(536) + cylinder(668, 150))

# 9. scope: many point-to-point links, then one route
posts = [(48, 56), (168, 40), (264, 88), (64, 152), (160, 176), (256, 168)]
links = [(0, 2), (0, 4), (0, 5), (1, 3), (1, 4), (1, 5), (2, 3), (2, 4), (3, 5), (0, 1), (3, 4)]
tangle = "".join(mute(f"M{posts[a][0] + 8} {posts[a][1] + 8}L{posts[b][0] + 8} {posts[b][1] + 8}", dashed=False) for a, b in links)
svg("many-links-to-one-route", "On the left, six systems tied by a tangle of point-to-point links; on the right, one route that Yam walks between them",
    tangle + "".join(tile(f"M{x} {y}h16v16h-16z") for x, y in posts)
    + ink("M336 32V208") + ink(f"M384 {G}H696")
    + "".join(tile(f"M{x} {G - 16}h16v16h-16z") for x in (392, 672)) + yam(480)
    + "".join(tile(f"M{x} 72h16v16h-16z") + mute(f"M{x + 8} 88V{G}") for x in (440, 600)),
    ground=False)

# 10. E1: the same route walked twice, one load delivered
steps = "".join(sq(x, G + 12, 6, MUTE) for x in range(72, 520, 32))
svg("replay-the-journey", "Yam walks a route it has already walked, over its own footprints, and the system holds one delivered load only",
    steps + yam(264) + accent("M360 168H400M390 160l10 8l-10 8")
    + gate(424) + tile(f"M560 {G}V96H680V{G}") + sq(612, 140, 16, BLUE) + mute("M576 120H664V180H576Z")
    + mute("M72 96H400", True) + mute("M390 88l10 8l-10 8", False))

print("written", len(list(OUT.glob("*.svg"))), "files")
