"""Diagrams 150 to 219: the overview page and the sections of the model pages."""
from drawing import BLUE, INK, RED, Diagram

ASYNC = {"color": BLUE, "dashed": True}
NO = {"color": RED, "dashed": True}


def chain(d, y, items, x=40, w=180, h=60, gap=50, labels=None, prefix="c", **kw):
    """A row of boxes linked left to right; an item is a label or (label, kind)."""
    ids = []
    for i, item in enumerate(items):
        label, kind = item if isinstance(item, tuple) else (item, "box")
        d.box(f"{prefix}{i}", label, x + i * (w + gap), y, w, h, kind)
        if i:
            d.edge(ids[-1], f"{prefix}{i}", labels[i - 1] if labels else "", **kw)
        ids.append(f"{prefix}{i}")
    return ids


def vert(d, a, b, label="", x=None, **kw):
    ax, ay, aw, ah = d.at[a]
    bx, by, bw, bh = d.at[b]
    if x is None:
        x = (max(ax, bx) + min(ax + aw, bx + bw)) / 2
    points = [(x, ay + ah), (x, by)] if by >= ay + ah else [(x, ay), (x, by + bh)]
    d.edge(a, b, label, via=points, straight=True, **kw)


def horiz(d, a, b, label="", y=None, **kw):
    ax, ay, aw, ah = d.at[a]
    bx, by, bw, bh = d.at[b]
    if y is None:
        y = (max(ay, by) + min(ay + ah, by + bh)) / 2
    points = [(ax + aw, y), (bx, y)] if bx >= ax + aw else [(ax, y), (bx + bw, y)]
    d.edge(a, b, label, via=points, straight=True, **kw)


def elbow(d, a, b, label="", mid=None, ya=None, yb=None, **kw):
    ax, ay, aw, ah = d.at[a]
    bx, by, bw, bh = d.at[b]
    ya = ay + ah / 2 if ya is None else ya
    yb = by + bh / 2 if yb is None else yb
    x1, x2 = (ax + aw, bx) if bx >= ax + aw else (ax, bx + bw)
    mid = (x1 + x2) / 2 if mid is None else mid
    d.edge(a, b, label, via=[(x1, ya), (mid, ya), (mid, yb), (x2, yb)], **kw)


def under(d, a, b, label, y, **kw):
    ax, ay, aw, ah = d.at[a]
    bx, by, bw, bh = d.at[b]
    d.edge(a, b, label, via=[(ax + aw / 2, ay + ah), (ax + aw / 2, y), (bx + bw / 2, y), (bx + bw / 2, by + bh)], **kw)


def roles_row(d, y, entry, flow, connector, emitter="<b>Emitter</b>", system="<b>System</b>", flow_kind="box"):
    return chain(d, y, [(emitter, "ext"), entry, (flow, flow_kind), connector, (system, "db")], w=144, h=70, gap=50, prefix="r")


# ---------------------------------------------------------------- overview page

d = Diagram("150-roles-and-transport", "Three roles and one transport", 1000, 320)
roles_row(d, 80, "<b>Entry</b><br>translates,<br>decides nothing", "<b>Business flow</b><br>decides, sees no external format",
          "<b>Connector</b><br>translates,<br>protects the system", flow_kind="accent")
d.broker("bus", 130, 200, 646, 90, [("t1", "edi.orders.received", 110, 132), ("t2", "sales.order.created", 304, 132),
                                     ("t3", "erp.item.changed", 498, 132)])
for r, t in (("r1", "t1"), ("r2", "t2"), ("r3", "t3")):
    vert(d, r, t, "publishes", **ASYNC)
d.write()

d = Diagram("151-how-the-site-is-organized", "From the normative model to experience", 1000, 330)
d.box("l1", "Normative", 30, 60, 240, 240, "layer")
d.box("m", "<b>The model</b><br>roles, vocabulary, limits", 50, 100, 200, 60, "accent")
d.box("p", "<b>Principles</b><br>A to F, 29 identifiers", 50, 210, 200, 60)
d.box("l2", "Guidance and examples", 310, 60, 420, 240, "layer")
d.box("pa", "<b>Integration patterns</b>", 330, 100, 180, 60)
d.box("cs", "<b>Case studies</b>", 530, 100, 180, 60)
d.box("ri", "<b>Reference implementation</b>", 330, 210, 180, 60)
d.box("ai", "<b>AI and agents</b>", 530, 210, 180, 60)
d.box("l3", "Experience", 770, 60, 200, 240, "layer")
d.box("fn", "<b>Field notes</b><br>lessons that revise the model", 785, 150, 170, 70, "soft")
vert(d, "m", "p", "stated as")
horiz(d, "l1", "l2", y=185)
horiz(d, "l2", "l3", y=185)
d.write()

d = Diagram("152-normative-terms", "What follows when a principle is not followed", 820, 300)
ROWS = [("must", "<b>must</b><br>mandatory", "A written, dated derogation,<br>approved by the design authority (F6)", "accent"),
        ("should", "<b>should</b><br>default behavior", "A justification recorded<br>in the catalog", "box"),
        ("may", "<b>may</b><br>allowed, never required", "Nothing, left to the judgment of the team", "box")]
for i, (k, left, right, kind) in enumerate(ROWS):
    d.box(k, left, 40, 70 + i * 76, 200, 54, kind)
    d.box(k + "r", right, 420, 70 + i * 76, 360, 54, "soft" if i == 0 else "box")
    horiz(d, k, k + "r", "if not followed")
d.write()

# ---------------------------------------------------------------- scope and assumptions

d = Diagram("153-scope-map", "What the model covers, and what it leaves to others", 1000, 350)
d.box("o1", "<b>User interfaces</b><br>a screen that calls a system", 40, 100, 210, 60, "ext")
d.box("o2", "<b>Inside one application</b><br>modules released together", 40, 210, 210, 60, "ext")
d.box("in", "In scope", 290, 60, 420, 260, "layer")
d.box("i1", "<b>A2A</b> · between the applications of the enterprise", 310, 100, 380, 50, "accent")
d.box("i2", "<b>B2B</b> · with external partners", 310, 170, 380, 50)
d.box("i3", "<b>Every trigger</b> · request, file, schedule, event, data change", 310, 240, 380, 50)
d.box("o3", "<b>Analytical pipelines</b><br>bulk loading of warehouses", 750, 150, 210, 70, "ext")
d.write()

d = Diagram("154-growth-of-direct-links", "Direct links grow faster than systems", 1000, 360)
d.box("la", "Without rules", 30, 60, 440, 270, "layer")
for k, (x, y) in {"s1": (70, 110), "s2": (290, 110), "s3": (70, 220), "s4": (290, 220)}.items():
    d.box(k, "System", x, y, 120, 44, "ext")
horiz(d, "s1", "s2", both=True, **NO)
horiz(d, "s3", "s4", both=True, **NO)
vert(d, "s1", "s3", both=True, **NO)
vert(d, "s2", "s4", both=True, **NO)
d.box("n1", "10 systems: up to 45 links · 30 systems: up to 435<br>each with its format, schedule and access", 50, 280, 400, 40, "text")
d.box("lb", "With the model", 530, 60, 440, 270, "layer")
d.box("core", "<b>Components and bus</b><br>published languages, events", 560, 110, 380, 60, "accent")
for i in range(4):
    d.box(f"t{i}", "System", 560 + i * 97, 240, 89, 44, "ext")
    vert(d, "core", f"t{i}", both=True)
d.box("n2", "One access per system, whatever the number of consumers", 550, 290, 400, 30, "text")
d.write()

d = Diagram("155-cases-at-the-border-of-the-scope", "At the border of the scope stand an emitter on one side and a subscriber on the other", 1000, 240)
chain(d, 90, [("<b>Web shop</b><br>sends orders", "ext"), "<b>Entry</b><br>the web shop is an emitter", ("<b>The estate</b><br>flows, connectors, bus", "accent"),
              ("<b>Analytical platform</b><br>a subscriber like any other", "ext")], w=200, h=64, gap=40)
d.write()

d = Diagram("156-assumptions-and-what-they-justify", "Each assumption justifies a part of the model", 960, 370)
ROWS = [("Several heterogeneous systems,<br>some of them core systems", "<b>A3</b> · a single access point protects them"),
        ("Several teams that develop<br>flows independently", "<b>A4, B1</b> · ownership and contracts"),
        ("A long life, in which systems<br>and partners will change", "<b>A1, A2</b> · the double translation pays back"),
        ("A need for traceability", "<b>F1</b> · the catalog says who depends on what")]
for i, (left, right) in enumerate(ROWS):
    d.box(f"a{i}", left, 40, 70 + i * 72, 340, 52, "ext")
    d.box(f"b{i}", right, 540, 70 + i * 72, 380, 52)
    horiz(d, f"a{i}", f"b{i}", "justifies")
d.write()

d = Diagram("157-conforms-or-not", "A chain conforms or it does not, principle by principle", 1000, 310)
d.box("ch", "<b>An integration chain</b>", 40, 130, 190, 60, "ext")
d.box("q", "<b>Each question</b><br>of the checklist", 300, 120, 200, 80, "accent")
d.box("r1", "<b>Conforms</b> · yes, with its evidence", 620, 70, 340, 50)
d.box("r2", "<b>Derogation</b> · no on a must principle, covered in writing", 620, 135, 340, 50, "soft")
d.box("r3", "<b>Nonconformity</b> · no, and nothing covers it", 620, 200, 340, 50)
horiz(d, "ch", "q")
for r in ("r1", "r2", "r3"):
    elbow(d, "q", r, ya=160)
d.box("n", "There is no level of maturity between these results", 620, 262, 340, 30, "text")
d.write()

d = Diagram("158-relation-to-other-approaches", "What the model borrows, and what it adds", 1000, 370)
APPROACHES = ["<b>Central bus (ESB)</b><br>one place to translate", "<b>API-led</b><br>layers, single access per system", "<b>Event-driven</b><br>events by default, complete facts",
              "<b>Domain-driven design</b><br>domains, published languages", "<b>Data mesh</b><br>domain ownership, contracts"]
d.box("arch", "<b>RMIA</b> · combines parts of each", 40, 200, 920, 50, "accent")
for i, label in enumerate(APPROACHES):
    d.box(f"p{i}", label, 40 + i * 188, 70, 168, 74, "ext")
    vert(d, f"p{i}", "arch")
d.box("adds", "<b>and adds</b> · an owner for every trigger · rules for batches and waits · governance that machines can check", 40, 300, 920, 46, "soft")
vert(d, "arch", "adds")
d.write()

d = Diagram("159-an-estate-conforms-over-time", "An estate does not have to conform all at once", 1000, 220)
chain(d, 90, [("<b>Historical link</b><br>predates the model", "ext"), "<b>Declared</b><br>with an owner (F1)", "<b>Derogation</b><br>recorded, with a review date (F6)",
              ("<b>Review date</b><br>a chance to close the gap", "accent")], w=200, h=64, gap=40)
d.write()

# ---------------------------------------------------------------- vocabulary

d = Diagram("160-vocabulary-map", "The seven groups of terms and how they relate", 1000, 340)
chain(d, 80, ["<b>Actors and scopes</b><br>system, emitter, domain, owner", ("<b>Components</b><br>entry, flow, connector, bus", "accent"),
              "<b>Contracts and data</b><br>published language, contract, copy", "<b>Triggering and messages</b><br>trigger, command, event, wait"], w=200, h=70, gap=40)
d.box("gov", "<b>Governance</b><br>catalog, access, derogation", 40, 230, 200, 70, "soft")
d.box("coord", "<b>Coordination</b><br>orchestration, choreography", 280, 230, 200, 70, "soft")
d.box("rel", "<b>Reliability</b><br>idempotency key, replay, retry", 760, 230, 200, 70, "soft")
vert(d, "gov", "c0", "declares")
vert(d, "coord", "c1", "links")
vert(d, "rel", "c3", "protects")
d.write()

d = Diagram("161-actors-and-scopes", "Who sends, who decides, who holds the data", 1000, 390)
d.box("em", "<b>Emitter</b><br>sends into the estate", 40, 140, 170, 70, "ext")
d.box("dom", "A domain", 280, 60, 420, 240, "layer")
d.box("own", "<b>Owner</b> · a named team that decides and answers", 310, 100, 360, 50, "accent")
d.box("bo", "<b>Business owner</b> · decides the rules, receives business alerts", 310, 225, 360, 50)
d.box("sys", "<b>System</b><br>master of its data", 780, 130, 170, 90, "db")
horiz(d, "em", "dom", y=188)
horiz(d, "dom", "sys", y=188)
d.box("da", "<b>Design authority</b> · decides what cannot be automated, namely a new system, a published language, a derogation", 40, 325, 910, 44, "soft")
d.write()

d = Diagram("162-components", "Components, adapters and the integration chain", 1000, 290)
roles_row(d, 80, "<b>Entry</b> · adapter<br>one profile per emitter", "<b>Business flow</b><br>one process of a domain",
          "<b>Connector</b> · adapter<br>one quota per consumer", flow_kind="accent")
d.box("ic", "<b>Integration chain</b> · the whole sequence, from the initial trigger to the final effect", 40, 200, 920, 46, "soft")
d.write()

d = Diagram("163-contracts-and-data", "A contract between a provider and its consumers; a copy derived from its master", 1000, 380)
d.box("cons", "<b>Consumer</b>", 40, 80, 190, 60)
d.box("ct", "<b>Contract</b> · versioned<br>operations, events, schemas, service level", 370, 70, 260, 80, "accent")
d.box("prov", "<b>Provider</b>", 770, 80, 190, 60)
horiz(d, "cons", "ct", "depends on")
horiz(d, "prov", "ct", "offers")
d.box("test", "<b>Contract tests</b><br>one set per consumer", 770, 210, 190, 60, "soft")
vert(d, "test", "prov", "run at each change")
d.box("ms", "<b>Master system</b>", 40, 270, 190, 80, "db")
d.box("copy", "<b>Local copy</b><br>derived, never modified locally", 370, 280, 260, 60)
horiz(d, "ms", "copy", "events", **ASYNC)
d.write()

d = Diagram("164-command-event-document", "Three kinds of message", 1000, 400)
ROWS = [("<b>Sender</b>", "<b>Command</b> · do this", "<b>One recipient</b><br>which may refuse", "accent", {}),
        ("<b>Publisher</b>", "<b>Event</b> · this happened", "<b>Subscribers</b><br>unknown to the publisher", "soft", ASYNC),
        ("<b>Sender</b>", "<b>Document</b> · the message holds<br>a location and a fingerprint", "<b>Receiver</b><br>fetches the content", "box", {})]
for i, (a, b, c, kind, kw) in enumerate(ROWS):
    y = 70 + i * 110
    d.box(f"a{i}", a, 40, y, 200, 60)
    d.box(f"b{i}", b, 360, y, 280, 60, kind)
    d.box(f"c{i}", c, 760, y, 200, 60)
    horiz(d, f"a{i}", f"b{i}", **kw)
    horiz(d, f"b{i}", f"c{i}", **kw)
d.write()

d = Diagram("165-reliability-terms", "From a failure to a replay without a duplicate", 1000, 330)
chain(d, 80, [("<b>A message fails</b>", "ext"), "<b>Retry</b><br>technical, at one level", "<b>Error queue</b><br>observable, alert to the owner",
              ("<b>Replay</b><br>no duplicate effect", "accent")], w=190, h=64, gap=53)
d.box("key", "<b>Idempotency key</b> · the receiver recognizes what it has already processed", 526, 200, 433, 46, "soft")
vert(d, "key", "c3", x=864)
d.box("comp", "<b>Compensation</b> is another thing, where the business flow undoes steps already done when a later step fails", 40, 265, 920, 40, "text")
d.write()

d = Diagram("166-orchestration-and-choreography", "Orchestration inside a domain, choreography between domains", 1000, 330)
d.box("la", "Orchestration · inside a domain", 30, 60, 450, 240, "layer")
d.box("fl", "<b>One business flow</b> · knows the order of the steps", 60, 105, 390, 50, "accent")
for i in range(3):
    d.box(f"s{i}", f"Step {i + 1}", 60 + i * 140, 220, 110, 44)
    vert(d, "fl", f"s{i}")
d.box("lb", "Choreography · between domains", 520, 60, 450, 240, "layer")
chain(d, 150, ["<b>Flow</b><br>sales", "<b>Flow</b><br>logistics", "<b>Flow</b><br>finance"], x=545, w=90, h=60, gap=65, labels=["event", "event"], prefix="f", **ASYNC)
d.box("nb", "No flow drives the whole; each keeps its owner", 545, 240, 400, 30, "text")
d.write()

d = Diagram("167-governance-terms", "The declared map compared with the observed map", 1000, 320)
d.box("cat", "<b>Catalog</b><br>components, contracts, triggers, accesses", 40, 80, 230, 64)
d.box("obs", "<b>Calls, traces, reads</b>", 40, 210, 230, 64, "ext")
d.box("dm", "<b>Declared map</b>", 330, 80, 160, 64)
d.box("om", "<b>Observed map</b>", 330, 210, 160, 64)
d.box("cmp", "<b>Comparison</b>", 550, 140, 150, 74, "accent")
d.box("a1", "<b>Anomaly</b><br>observed, not declared", 760, 80, 200, 64)
d.box("a2", "<b>Candidate for removal</b><br>declared, never observed", 760, 210, 200, 64)
horiz(d, "cat", "dm")
horiz(d, "obs", "om")
elbow(d, "dm", "cmp", yb=160)
elbow(d, "om", "cmp", yb=195)
elbow(d, "cmp", "a1", ya=160)
elbow(d, "cmp", "a2", ya=195)
d.write()

# ---------------------------------------------------------------- anatomy of a chain

d = Diagram("168-steps-of-a-chain", "Along the steps of a chain, translation and decision never share a component", 1000, 280)
chain(d, 80, [("<b>Trigger</b><br>the role that owns it", "ext"), "<b>Acquisition</b><br>entry, or connector", "<b>Translation</b><br>entry, connector",
              ("<b>Decision</b><br>business flow", "accent"), "<b>Effect</b><br>connector, business flow"], w=150, h=64, gap=42)
d.box("obs", "<b>Observation</b> · every message carries the identifier of the chain; failures, rejections and absences reach an owner", 40, 195, 918, 46, "soft")
d.write()

d = Diagram("169-the-five-triggers", "Each of the five triggers has an owner, and its absence is watched", 1000, 470)
ROWS = [("<b>Request</b> · the web shop sends a basket", "The entry of the channel", "A drop in volume below a threshold"),
        ("<b>File</b> · a distributor drops orders", "The entry of the emitter", "No file by the end of the window"),
        ("<b>Time</b> · the monthly close at 02:00", "The business flow of the domain", "Not started, or not finished in the window"),
        ("<b>Event</b> · sales.order.created", "The subscribing component", "No event where some were expected"),
        ("<b>Data change</b> · a price entered in the ERP", "The connector of the system", "No change where changes are normal")]
for i, (t, owner, absence) in enumerate(ROWS):
    y = 70 + i * 76
    d.box(f"t{i}", t, 40, y, 290, 52, "ext")
    d.box(f"o{i}", owner, 390, y, 230, 52, "accent" if i == 2 else "box")
    d.box(f"a{i}", absence, 680, y, 280, 52, "soft")
    horiz(d, f"t{i}", f"o{i}")
    horiz(d, f"o{i}", f"a{i}")
d.write()

d = Diagram("170-what-each-role-receives-and-produces", "What each role receives and what it produces", 1000, 330)
ROWS = [("Requests and files from an emitter", "<b>Entry</b>", "Commands, documents, events, in a published language"),
        ("Commands, documents, events", "<b>Business flow</b>", "Calls to connectors, events, waits"),
        ("Synchronous calls, commands addressed to it", "<b>Connector</b>", "Answers, events, deliveries to its system")]
for i, (a, role, b) in enumerate(ROWS):
    y = 70 + i * 82
    d.box(f"a{i}", a, 40, y, 280, 56, "ext")
    d.box(f"r{i}", role, 380, y, 180, 56, "accent" if i == 1 else "box")
    d.box(f"b{i}", b, 620, y, 340, 56)
    horiz(d, f"a{i}", f"r{i}")
    horiz(d, f"r{i}", f"b{i}")
d.write()

d = Diagram("171-the-date-and-the-way-to-extract", "In a nightly extraction, the date belongs to the flow and the way to extract to the connector", 1000, 290)
d.box("fl", "<b>Business flow</b><br>owns the schedule", 40, 90, 230, 64, "accent")
d.box("cx", "<b>Connector</b><br>owns the way to extract", 420, 90, 230, 64)
d.box("erp", "<b>ERP</b>", 800, 80, 150, 84, "db")
horiz(d, "fl", "cx", "command")
horiz(d, "cx", "erp", "extracts")
under(d, "cx", "fl", "extraction-ready event", 230, **ASYNC)
d.write()

d = Diagram("172-a-chain-across-domains", "One chain, three flows, no call between them", 1000, 270)
chain(d, 80, ["<b>sales-flow</b>", ("<b>logistics flow</b><br>prepares and ships", "accent"), "<b>billing-flow</b><br>invoices"], w=200, h=64, gap=160,
      labels=["sales.order.created", "shipment published"], **ASYNC)
d.box("cid", "<b>One correlation identifier</b> · created at the first trigger, carried by every message (F3)", 40, 190, 920, 46, "soft")
d.write()

d = Diagram("173-a-partner-that-sends-and-receives", "A partner that sends and receives has an entry and a connector", 1000, 300)
d.box("pa", "<b>Partner</b>", 40, 70, 160, 190, "ext")
d.box("en", "<b>Entry</b><br>for what the partner sends", 310, 70, 260, 64)
d.box("cx", "<b>Connector</b><br>for what the partner is sent", 310, 196, 260, 64)
d.box("fl", "<b>Business flow</b>", 690, 70, 200, 190, "accent")
horiz(d, "pa", "en", "sends", y=102)
horiz(d, "en", "fl", "calls", y=102)
horiz(d, "fl", "cx", "calls", y=228)
horiz(d, "cx", "pa", "delivers", y=228)
d.box("n", "Two contracts", 380, 150, 120, 30, "text")
d.write()

# ---------------------------------------------------------------- layered overview

d = Diagram("174-two-directions-of-trust", "Two adapters, two directions of trust", 1000, 250)
roles_row(d, 80, "<b>Entry</b><br>defends the estate (validates, rejects)", "<b>Business flow</b><br>decides",
          "<b>Connector</b><br>protects the system (quotas, retries)", emitter="<b>Emitter</b><br>not controlled", system="<b>System</b><br>depended on")
d.box("n1", "The entry faces an emitter the organization does not control", 40, 175, 440, 30, "text")
d.box("n2", "The connector faces a system the organization depends on", 560, 175, 400, 30, "text")
d.write()

d = Diagram("175-the-event-bus", "The bus decouples those who publish from those who subscribe", 1000, 330)
d.box("pub", "<b>Publisher</b><br>does not know who reads", 40, 110, 200, 70)
d.broker("bus", 340, 85, 320, 120, [("t1", "sales.order.created")])
d.box("s1", "<b>Subscriber</b>", 760, 85, 200, 50)
d.box("s2", "<b>New subscriber</b><br>no change for the publisher", 760, 150, 200, 55, "accent")
horiz(d, "pub", "t1", **ASYNC)
horiz(d, "t1", "s1", **ASYNC)
horiz(d, "t1", "s2", **ASYNC)
d.box("doc", "A topic is durable, ordered per key and replayable, with one producer. Large documents are stored aside; the event carries their reference and their fingerprint (C4)", 340, 240, 620, 60, "text")
d.write()

d = Diagram("176-what-each-layer-knows", "Each role knows one external format at most", 1000, 230)
chain(d, 90, [("Format of<br>the emitter", "ext"), "<b>Entry</b>", ("Published<br>language", "soft"), ("<b>Business<br>flow</b>", "accent"), ("Published<br>language", "soft"),
              "<b>Connector</b>", ("Format of<br>the system", "ext")], w=110, h=64, gap=24)
d.write()

d = Diagram("177-a-chain-from-end-to-end", "The capture of a web order takes three synchronous hops and one event", 1000, 370)
chain(d, 80, [("<b>Web shop</b>", "ext"), "<b>web-api</b>", ("<b>sales-flow</b>", "accent"), "<b>cnx-erp</b>", ("<b>ERP</b>", "db")], w=144, h=64, gap=50,
      labels=["1", "2", "3", ""])
d.broker("bus", 428, 190, 338, 86, [("t1", "sales.order.created")])
d.box("wms", "<b>cnx-wms</b>", 428, 300, 144, 50)
d.box("w", "<b>WMS</b>", 622, 290, 144, 66, "db")
vert(d, "c2", "t1", "4 publishes", x=562, **ASYNC)
vert(d, "t1", "wms", "5 at its own pace", x=562, **ASYNC)
horiz(d, "wms", "w")
d.write()

d = Diagram("178-the-bus-is-not-a-layer", "The bus is a channel beside the roles, never a fourth layer", 940, 380)
d.box("la", "Misreading", 30, 60, 380, 290, "layer")
for i, label in enumerate(["Entries", "Business flows", "<b>Event bus as a layer</b>", "Connectors"]):
    d.box(f"m{i}", label, 110, 100 + i * 60, 220, 44, "ext")
d.box("lb", "The model", 470, 60, 440, 290, "layer")
d.broker("bus", 760, 100, 140, 230, [("t1", "sales.order.created", 10, 120)])
for i, label in enumerate(["<b>Entries</b>", "<b>Business flows</b>", "<b>Connectors</b>"]):
    d.box(f"r{i}", label, 500, 110 + i * 80, 200, 44, "accent" if i == 1 else "box")
    horiz(d, f"r{i}", "t1", both=True, **ASYNC)
d.write()

d = Diagram("179-what-the-model-leaves-open", "The model fixes responsibilities; each implementation proves how it meets them", 1000, 210)
chain(d, 85, [("<b>The model fixes</b><br>roles, directions, responsibilities", "accent"), "<b>An implementation chooses</b><br>components, products, packaging",
              ("<b>Mapping table</b><br>a mechanism for each principle (F5)", "soft")], w=260, h=64, gap=70)
d.write()

# ---------------------------------------------------------------- component boundaries

d = Diagram("180-one-reason-to-change", "A good boundary gives a component one reason to change", 1000, 340)
d.box("la", "A flow named after two systems", 30, 60, 450, 250, "layer")
for i, label in enumerate(["The ERP changes", "The CRM changes", "A process changes"]):
    d.box(f"w{i}", label, 50, 105 + i * 65, 170, 44, "ext")
d.box("bad", "<b>ERP-CRM flow</b><br>no single owner", 300, 160, 160, 64)
elbow(d, "w0", "bad", yb=175, **NO)
horiz(d, "w1", "bad", **NO)
elbow(d, "w2", "bad", yb=209, **NO)
d.box("lb", "A flow per process", 520, 60, 450, 250, "layer")
d.box("g", "A rule of order capture changes", 540, 160, 180, 64, "ext")
d.box("good", "<b>sales-flow</b><br>one process, one owner", 790, 160, 160, 64, "accent")
horiz(d, "g", "good")
d.write()

d = Diagram("181-dividing-entries", "An entry per emitter and format, never per message type", 1000, 370)
ROWS = [("<b>Twenty distributors</b><br>the same EDI standard", "<b>edi-gateway</b><br>twenty profiles, no new code", "become", "accent", {}),
        ("<b>A carrier</b><br>a format of its own", "<b>Its own entry</b>, or a new source<br>in an existing tracking entry", "gets", "box", {}),
        ("<b>One distributor</b><br>orders, cancellations, acknowledgments", "<b>Three entries</b><br>one per message type", "never", "ext", NO)]
for i, (a, b, label, kind, kw) in enumerate(ROWS):
    y = 75 + i * 95
    d.box(f"a{i}", a, 40, y, 300, 64, "ext")
    d.box(f"b{i}", b, 560, y, 400, 64, kind)
    horiz(d, f"a{i}", f"b{i}", label, **kw)
d.write()

d = Diagram("182-dividing-business-flows", "Two flows in one domain when their rules change at a different pace", 1000, 330)
d.box("we", "<b>web-api</b>", 40, 100, 150, 60)
d.box("ee", "<b>edi-gateway</b>", 40, 210, 150, 60)
d.box("dom", "Sales domain", 250, 60, 330, 240, "layer")
d.box("sf", "<b>sales-flow</b><br>rules change with each campaign", 275, 100, 280, 60, "accent")
d.box("ef", "<b>edi-sales-flow</b><br>rules change with the contracts", 275, 210, 280, 60, "accent")
d.box("cx", "<b>cnx-erp</b>", 660, 155, 140, 60)
d.box("erp", "<b>ERP</b>", 860, 145, 100, 80, "db")
horiz(d, "we", "sf")
horiz(d, "ee", "ef")
elbow(d, "sf", "cx", yb=172)
elbow(d, "ef", "cx", yb=198)
horiz(d, "cx", "erp")
d.write()

d = Diagram("183-splitting-a-connector", "A connector is split by domain, and each object moves to one of them", 1000, 360)
d.box("la", "Before", 30, 60, 440, 270, "layer")
d.box("a1", "<b>sales-flow</b>", 50, 110, 130, 54)
d.box("a2", "<b>billing-flow</b>", 50, 230, 130, 54)
d.box("ac", "<b>cnx-erp</b><br>two teams, one component", 230, 160, 130, 74)
d.box("ae", "<b>ERP</b>", 390, 157, 66, 80, "db")
elbow(d, "a1", "ac", yb=180)
elbow(d, "a2", "ac", yb=214)
horiz(d, "ac", "ae")
d.box("lb", "After", 520, 60, 450, 270, "layer")
d.box("b1", "<b>sales-flow</b>", 540, 110, 120, 54)
d.box("b2", "<b>billing-flow</b>", 540, 230, 120, 54)
d.box("c1", "<b>cnx-erp-sales</b><br>orders, customers", 700, 105, 150, 64, "accent")
d.box("c2", "<b>cnx-erp-finance</b><br>invoices", 700, 225, 150, 64, "accent")
d.box("be", "<b>ERP</b>", 888, 157, 66, 80, "db")
horiz(d, "b1", "c1")
horiz(d, "b2", "c2")
elbow(d, "c1", "be", yb=180)
elbow(d, "c2", "be", yb=214)
d.write()

d = Diagram("184-division-by-consumer", "A new consumer subscribes; it never gets a connector of its own", 1000, 360)
d.box("la", "Division by consumer", 30, 60, 450, 270, "layer")
d.box("r1", "Reporting", 50, 110, 110, 54, "ext")
d.box("r2", "Web site", 50, 230, 110, 54, "ext")
d.box("x1", "Connector for reporting", 200, 110, 130, 54)
d.box("x2", "Connector for the web site", 200, 230, 130, 54)
d.box("e1", "<b>ERP</b><br>items", 380, 150, 80, 94, "db")
horiz(d, "r1", "x1")
horiz(d, "r2", "x2")
elbow(d, "x1", "e1", yb=180, **NO)
elbow(d, "x2", "e1", yb=214, **NO)
d.box("lb", "One connector, one stream", 520, 60, 450, 270, "layer")
d.box("cx", "<b>cnx-erp</b>", 540, 165, 100, 64, "accent")
d.box("st", "erp.item.changed", 680, 172, 130, 50, "soft")
d.box("s1", "Reporting", 860, 110, 96, 54, "ext")
d.box("s2", "Web site", 860, 230, 96, 54, "ext")
horiz(d, "cx", "st", **ASYNC)
elbow(d, "st", "s1", ya=186, **ASYNC)
elbow(d, "st", "s2", ya=208, **ASYNC)
d.write()

d = Diagram("185-ownership-follows-the-boundary", "The owner is the team that answers for the reason a component changes", 1000, 330)
ROWS = [("<b>Partner relations team</b><br>knows when and why formats change", "<b>Entries</b> of partners"),
        ("<b>The domain</b><br>a business owner and a technical owner", "<b>Business flows</b>"),
        ("<b>The team that knows the system</b><br>told first when it changes", "<b>Connectors</b>")]
for i, (team, comp) in enumerate(ROWS):
    y = 70 + i * 82
    d.box(f"t{i}", team, 40, y, 380, 58, "ext")
    d.box(f"c{i}", comp, 620, y, 340, 58, "accent" if i == 1 else "box")
    horiz(d, f"t{i}", f"c{i}", "owns")
d.write()

# ---------------------------------------------------------------- lifecycle

d = Diagram("186-a-component-as-a-product", "What a component managed as a product holds", 1000, 260)
d.box("comp", "<b>A component</b> · entry, business flow or connector", 40, 180, 920, 50, "accent")
PARTS = ["<b>An owner</b><br>decides and answers", "<b>A contract</b><br>versioned", "<b>A list of consumers</b><br>every approved access",
         "<b>A backlog</b><br>requests of consumers", "<b>A service level</b><br>what consumers rely on"]
for i, label in enumerate(PARTS):
    d.box(f"p{i}", label, 40 + i * 188, 70, 168, 64)
    vert(d, f"p{i}", "comp")
d.write()

d = Diagram("187-the-steps-of-a-component", "From the proposal to the retirement, each step leaves evidence in the catalog", 1000, 220)
chain(d, 80, ["<b>Propose</b><br>contract, triggers, dependencies", "<b>Validate</b><br>automatic checks first", ("<b>Publish</b><br>in the catalog, versioned", "accent"),
              "<b>Evolve</b><br>minor in place, major beside", ("<b>Retire</b><br>no traffic observed", "ext")], w=160, h=76, gap=30)
d.write()

d = Diagram("188-states-of-a-contract-version", "The four states of a contract version, and who may use each", 1000, 220)
chain(d, 85, ["<b>Proposed</b><br>no one in production", ("<b>Published</b><br>any approved consumer", "accent"), ("<b>Deprecated</b><br>existing consumers only", "soft"),
              ("<b>Retired</b><br>no one; number never reused", "ext")], w=200, h=64, gap=40)
d.write()

d = Diagram("189-an-internal-change-stops-at-the-adapter", "An upgrade of the system changes its connector and nothing else", 1000, 220)
chain(d, 85, [("<b>ERP upgrade</b>", "ext"), ("<b>cnx-erp</b><br>changes inside", "accent"), ("<b>Contract</b><br>unchanged", "soft"),
              "<b>Consumers</b><br>notice nothing, as the tests prove"], w=200, h=64, gap=40)
d.write()

d = Diagram("190-classifying-a-change", "A change is compatible when no existing consumer can notice it", 1000, 320)
d.box("ch", "<b>A change</b><br>to a contract", 40, 135, 170, 64, "ext")
d.box("q", "<b>Can an existing consumer notice it?</b>", 290, 127, 220, 80, "accent")
d.box("r1", "<b>No</b> · a minor version, replaced in place", 620, 70, 340, 54)
d.box("r2", "<b>Yes</b> · a new major version, beside the old one", 620, 140, 340, 54)
d.box("r3", "<b>Meaning changed, form unchanged</b><br>treated as breaking (Q9)", 620, 210, 340, 60, "soft")
horiz(d, "ch", "q")
for r in ("r1", "r2", "r3"):
    elbow(d, "q", r, ya=167)
d.write()

d = Diagram("191-two-versions-side-by-side", "Two major versions run side by side until the use of the old one is zero", 1000, 330)
chain(d, 70, ["<b>Announcement</b><br>date given to every consumer", "<b>Coexistence</b><br>both versions served", "<b>Measurement</b><br>use per version and consumer",
              ("<b>Retirement</b><br>when measured use is zero", "ext")], w=200, h=64, gap=40)
d.box("v1", "<b>v1</b> · served until its use has died out", 40, 180, 720, 44, "soft")
d.box("v2", "<b>v2</b> · new consumers start here", 40, 250, 920, 44, "accent")
d.write()

d = Diagram("192-proof-of-non-regression", "Contract tests of consumers run at every change of the provider", 1000, 310)
d.box("ca", "<b>Consumer A</b><br>what it sends and reads", 40, 80, 200, 60, "ext")
d.box("cb", "<b>Consumer B</b><br>the fields it relies on", 40, 190, 200, 60, "ext")
d.box("t", "<b>Contract tests</b><br>kept with the provider", 320, 130, 190, 70, "soft")
d.box("run", "<b>Pipeline of the provider</b><br>at every change", 590, 130, 180, 70, "accent")
d.box("ok", "<b>Pass</b><br>delivered", 840, 80, 120, 60)
d.box("ko", "<b>Fail</b><br>breaking", 840, 190, 120, 60)
elbow(d, "ca", "t", yb=150)
elbow(d, "cb", "t", yb=180)
horiz(d, "t", "run")
elbow(d, "run", "ok", ya=150)
elbow(d, "run", "ko", ya=180)
d.write()

d = Diagram("193-retiring-a-component", "A component is retired in a fixed order", 1000, 290)
chain(d, 80, ["<b>1 · Triggers stopped</b><br>nothing new starts", "<b>2 · Waits</b><br>closed or moved", "<b>3 · Accesses removed</b><br>both ways",
              ("<b>4 · Status retired</b><br>date and reason", "accent")], w=200, h=64, gap=40)
d.box("om", "<b>Observed map</b> · confirms that no exchange involves the component any longer", 40, 200, 920, 46, "soft")
d.write()

# ---------------------------------------------------------------- blind spots

d = Diagram("194-the-naive-model", "The naive model knows requests, and nothing of what starts without one", 1000, 360)
chain(d, 75, [("<b>Channel</b>", "ext"), "<b>Process</b>", ("<b>Systems</b>", "db")], w=200, h=70, gap=160, labels=["request", "call"])
d.box("lay", "No place in the naive model", 30, 190, 940, 140, "layer")
for i, label in enumerate(["<b>A date</b><br>the monthly close", "<b>A file</b><br>dropped by a partner", "<b>A change</b><br>inside a system", "<b>An event</b><br>from another flow"]):
    d.box(f"n{i}", label, 55 + i * 228, 240, 206, 60, "accent" if i == 0 else "box")
d.write()

d = Diagram("195-inventory-of-a-real-estate", "In a real estate, most flows start without anyone asking", 1000, 280)
FLOWS = [("<b>Web orders</b><br>requests", "box"), ("<b>Distributor orders</b><br>files", "soft"), ("<b>Invoices</b><br>a monthly close", "soft"),
         ("<b>Prices</b><br>changes in the ERP", "soft"), ("<b>Shipments</b><br>events from the warehouse", "soft"), ("<b>Stocks</b><br>a nightly reconciliation", "soft")]
for i, (label, kind) in enumerate(FLOWS):
    d.box(f"f{i}", label, 40 + (i % 3) * 320, 75 + (i // 3) * 90, 280, 60, kind)
d.box("n", "One flow in six starts with a request", 40, 250, 400, 24, "text")
d.write()

d = Diagram("196-triggers-without-an-owner", "A schedule hidden in a connector, and the same schedule declared by its flow", 1000, 300)
d.box("f1", "<b>Finance</b><br>moves the close", 40, 75, 200, 60, "ext")
d.box("bad", "<b>cnx-erp</b><br>schedule written in its code", 620, 75, 340, 60)
horiz(d, "f1", "bad", "backlog of the ERP team", **NO)
d.box("f2", "<b>Finance</b><br>moves the close", 40, 195, 200, 60, "ext")
d.box("good", "<b>Declared schedule</b><br>owned by billing-flow", 340, 195, 240, 60, "accent")
d.box("cx", "<b>cnx-erp</b><br>runs on command", 720, 195, 240, 60)
horiz(d, "f2", "good", "changes")
horiz(d, "good", "cx", "command")
d.write()

d = Diagram("197-data-that-goes-up", "An event goes up and creates no dependency; a polling flow creates one", 1000, 300)
d.box("cx", "<b>cnx-erp</b><br>does not know who reads", 40, 75, 240, 60)
d.box("ev", "erp.item.changed", 400, 80, 200, 50, "soft")
d.box("cf", "<b>catalog-flow</b>", 720, 75, 240, 60, "accent")
horiz(d, "cx", "ev", "publishes", **ASYNC)
horiz(d, "ev", "cf", **ASYNC)
d.box("cf2", "<b>catalog-flow</b>", 40, 195, 240, 60)
d.box("erp", "<b>ERP</b>", 720, 185, 240, 80, "db")
horiz(d, "cf2", "erp", "reads the ERP every ten minutes", **NO)
d.write()

d = Diagram("198-batches", "A file is carried by reference, and one bad line rejects one line", 1000, 330)
d.box("f", "<b>File</b><br>4,000 lines", 40, 100, 150, 64, "ext")
d.box("st", "<b>Stored aside</b><br>reference and fingerprint", 250, 100, 200, 64)
d.box("pr", "<b>Lines processed</b><br>one by one", 510, 100, 180, 64, "accent")
d.box("ok", "<b>3,999 processed</b>", 760, 70, 200, 50)
d.box("ko", "<b>1 rejected</b>, with its reason", 760, 145, 200, 50, "soft")
horiz(d, "f", "st")
horiz(d, "st", "pr")
elbow(d, "pr", "ok", ya=120)
elbow(d, "pr", "ko", ya=145)
d.box("f2", "<b>The same file</b><br>sent again", 40, 240, 150, 60, "ext")
d.box("dup", "Recognized by its fingerprint, and not processed twice", 250, 245, 440, 50)
horiz(d, "f2", "dup")
d.write()

d = Diagram("199-the-connector-as-a-trigger", "A change inside a system is detected by its connector", 1000, 310)
chain(d, 80, [("<b>A buyer</b><br>enters a price", "ext"), ("<b>ERP</b>", "db"), ("<b>cnx-erp</b><br>detects the change", "accent"), ("Price change<br>published", "soft")],
      w=180, h=70, gap=66)
d.box("bad", "A flow that reads the ERP itself", 286, 230, 180, 54)
vert(d, "bad", "c1", "never", **NO)
d.write()

d = Diagram("200-silent-absence", "A file that never comes produces no error; a deadline turns it into an alert", 1000, 220)
d.box("p", "<b>Partner</b><br>stops sending", 40, 85, 170, 64, "ext")
d.box("e", "<b>Entry</b><br>file expected before 10:00", 330, 85, 190, 64)
d.box("dl", "<b>Deadline passes</b>", 580, 85, 150, 64, "accent")
d.box("al", "<b>Alert</b><br>to the business owner", 790, 85, 170, 64, "soft")
horiz(d, "p", "e", "nothing arrives", color="#8d8d8d", dashed=True)
horiz(d, "e", "dl")
horiz(d, "dl", "al")
d.write()

d = Diagram("201-several-instances", "Three instances, one trigger, one processing", 1000, 320)
d.box("s", "<b>Schedule</b><br>fires once", 40, 135, 170, 64, "ext")
for i in range(3):
    d.box(f"i{i}", f"Instance {i + 1}", 310, 75 + i * 70, 170, 50)
d.box("one", "<b>One processing</b><br>whatever the number of instances", 620, 127, 240, 80, "accent")
elbow(d, "s", "i0", ya=150)
horiz(d, "s", "i1")
elbow(d, "s", "i2", ya=184)
elbow(d, "i0", "one", yb=147)
horiz(d, "i1", "one")
elbow(d, "i2", "one", yb=187)
d.box("n", "An idempotency key keeps the processing safe to run again", 310, 280, 550, 26, "text")
d.write()

d = Diagram("202-effects-at-a-date", "Between the entry of a price and its date, the wait has an owner", 1000, 310)
chain(d, 80, [("<b>12th</b><br>a price is entered", "ext"), ("<b>Wait persisted in the flow</b><br>owner, deadline, planned action", "accent"),
              "<b>1st of the month</b><br>the price applies, an event is published"], w=260, h=64, gap=70)
d.box("al", "If the date passes and nothing happens,<br>an alert goes to the owner", 340, 220, 320, 56, "soft")
vert(d, "c1", "al")
d.write()

d = Diagram("203-the-second-axis", "RMIA keeps the roles and adds a second axis", 1000, 350)
d.box("la", "What each component does", 30, 60, 300, 260, "layer")
for i, label in enumerate(["<b>Entry</b>", "<b>Business flow</b>", "<b>Connector</b>"]):
    d.box(f"r{i}", label, 60, 105 + i * 70, 240, 50)
d.box("lb", "What starts the chain", 380, 60, 590, 260, "layer")
QUESTIONS = ["<b>What starts it?</b><br>one of five triggers", "<b>Who owns that start?</b><br>a role, declared", "<b>What does it carry?</b><br>a message, a batch, a document",
             "<b>What if it does not come?</b><br>an absence alert"]
for i, label in enumerate(QUESTIONS):
    d.box(f"q{i}", label, 405 + (i % 2) * 280, 110 + (i // 2) * 100, 260, 64, "accent" if i == 0 else "soft")
d.write()

# ---------------------------------------------------------------- limits and open questions

d = Diagram("204-open-questions-map", "Thirteen open questions, by subject", 1000, 370)
THEMES = ["<b>Cost and size</b><br>Q1, Q8", "<b>Consistency and meaning</b><br>Q2, Q9", "<b>Boundaries</b><br>Q3, Q4, Q7", "<b>Coordination and governance</b><br>Q5, Q6",
          "<b>AI agents</b><br>Q10 to Q13"]
d.box("each", "<b>For each question</b> · position · why · what would change it · evidence wanted", 40, 200, 920, 50, "accent")
for i, label in enumerate(THEMES):
    d.box(f"t{i}", label, 40 + i * 188, 70, 168, 74)
    vert(d, f"t{i}", "each")
d.box("fn", "<b>Field notes and proposals</b> · an answered question keeps its identifier", 40, 300, 920, 46, "soft")
vert(d, "each", "fn")
d.write()

d = Diagram("205-q1-double-translation", "Q1 · Two translations where a direct mapping would be shorter", 1000, 280)
chain(d, 80, [("Format of<br>the partner", "ext"), ("<b>Entry</b><br>translates", "accent"), ("Published<br>language", "soft"), ("<b>Connector</b><br>translates", "accent"),
              ("Format of<br>the system", "ext")], w=150, h=64, gap=42)
under(d, "c0", "c4", "a direct mapping is shorter, and it ties the partner to the system", 220, **NO)
d.write()

d = Diagram("206-q2-eventual-consistency", "Q2 · A copy lags behind its master, and reconciliation measures the gap", 1000, 310)
d.box("m", "<b>Master system</b>", 40, 75, 200, 84, "db")
d.box("ev", "events", 380, 92, 160, 50, "soft")
d.box("c", "<b>Local copy</b><br>late for a short time", 700, 85, 260, 64)
horiz(d, "m", "ev", **ASYNC)
horiz(d, "ev", "c", **ASYNC)
d.box("rec", "<b>Reconciliation</b> · compares, alerts above a threshold", 40, 220, 920, 46, "accent")
vert(d, "rec", "m")
vert(d, "rec", "c")
d.write()

d = Diagram("207-q3-business-or-technical-rule", "Q3 · Where a rule belongs", 1000, 320)
d.box("r", "<b>A rule</b>", 40, 135, 150, 64, "ext")
d.box("q", "<b>May the business want to change it?</b>", 270, 127, 230, 80, "accent")
d.box("y", "<b>Yes</b> · in the business flow", 620, 70, 340, 54)
d.box("n", "<b>No</b> · it may stay in an adapter", 620, 140, 340, 54)
d.box("u", "<b>Unclear</b> · unit conversion, price rounding, line filtering", 620, 210, 340, 60, "soft")
horiz(d, "r", "q")
for k in ("y", "n", "u"):
    elbow(d, "q", k, ya=167)
d.write()

d = Diagram("208-q4-shared-objects", "Q4 · The customer, when no system is clearly its master", 1000, 320)
SYSTEMS = ["<b>CRM</b><br>contacts", "<b>ERP</b><br>billing accounts", "<b>Web shop</b><br>logins"]
d.box("q", "<b>Who is the master of the customer?</b>", 400, 127, 230, 80, "accent")
for i, label in enumerate(SYSTEMS):
    d.box(f"s{i}", label, 40, 65 + i * 85, 200, 64, "db")
elbow(d, "s0", "q", yb=147)
horiz(d, "s1", "q")
elbow(d, "s2", "q", yb=187)
d.box("rd", "<b>A reference-data domain?</b><br>the model does not yet say when", 720, 135, 240, 64, "soft")
horiz(d, "q", "rd", **ASYNC)
d.write()

d = Diagram("209-q5-choreography-across-domains", "Q5 · A chain that crosses five domains through events", 1000, 260)
chain(d, 80, ["<b>Flow</b><br>domain 1", "<b>Flow</b><br>domain 2", ("<b>Flow</b><br>domain 3", "accent"), "<b>Flow</b><br>domain 4", "<b>Flow</b><br>domain 5"],
      w=136, h=60, gap=60, labels=["event"] * 4, **ASYNC)
d.box("cid", "<b>Correlation identifier</b> · is it enough for the chain to stay readable?", 40, 180, 920, 46, "soft")
d.write()

d = Diagram("210-q6-governance-bottleneck", "Q6 · What machines check does not wait for the design authority", 1000, 300)
d.box("t", "<b>Teams</b><br>changes to deliver", 40, 125, 180, 64, "ext")
d.box("auto", "<b>Automatic checks</b>", 310, 125, 190, 64)
d.box("ok", "<b>Delivered</b>", 620, 70, 340, 54)
d.box("da", "<b>Design authority</b><br>a new system, a published language, a derogation", 620, 165, 340, 70, "accent")
horiz(d, "t", "auto")
elbow(d, "auto", "ok", "most changes", ya=145)
elbow(d, "auto", "da", "a few decisions", ya=170)
d.box("n", "From how many decisions a month must the authority be split by domain?", 40, 255, 700, 26, "text")
d.write()

d = Diagram("211-q7-hosted-services", "Q7 · A hosted service that pushes notifications", 1000, 300)
d.box("h", "<b>Hosted service</b><br>pushes notifications", 40, 120, 200, 70, "ext")
d.box("cx", "<b>Its connector</b> · current position<br>the notification is a data change of that system", 480, 70, 480, 64, "accent")
d.box("en", "<b>An entry?</b><br>when the notification carries a request, such as an order", 480, 180, 480, 64, "soft")
elbow(d, "h", "cx", ya=140)
elbow(d, "h", "en", ya=170, **ASYNC)
d.write()

d = Diagram("212-q8-size-of-the-organization", "Q8 · A possible start for a small organization", 1000, 220)
chain(d, 85, [("<b>A small organization</b><br>few systems, one team", "ext"), ("<b>A subset to confirm</b><br>A3, C1, E1, D3", "accent"),
              "<b>The rest of the model</b><br>added as teams and systems are added"], w=260, h=64, gap=70, labels=["starts with", "grows into"])
d.write()

d = Diagram("213-q9-semantic-contracts", "Q9 · A change of meaning that no check of form can see", 1000, 300)
chain(d, 80, [("<b>Provider</b><br>amount moves from net to gross", "ext"), ("<b>Schema unchanged</b><br>checks and contract tests pass", "box"),
              ("<b>Consumer</b><br>reads a wrong amount", "accent")], w=260, h=64, gap=70)
d.box("pos", "<b>Position today</b> · a change of meaning is treated as breaking and gets a new major version", 40, 205, 920, 46, "soft")
d.write()

d = Diagram("214-q10-agents-across-domains", "Q10 · Three valid calls by an agent, and a process without an owner", 1000, 330)
d.box("ag", "<b>Agent</b><br>one conversation", 40, 130, 180, 70, "ext")
d.box("d1", "<b>Sales</b> · order changed", 420, 70, 300, 50)
d.box("d2", "<b>Logistics</b> · delivery booked", 420, 140, 300, 50)
d.box("d3", "<b>Finance</b> · credit note fails", 420, 210, 300, 50)
elbow(d, "ag", "d1", "1", ya=150)
horiz(d, "ag", "d2", "2")
elbow(d, "ag", "d3", "3", ya=180, **NO)
d.box("q", "<b>Who compensates<br>the first two?</b>", 790, 130, 170, 70, "accent")
d.box("n", "Each call conforms; the sequence as a whole is declared nowhere", 420, 280, 540, 26, "text")
d.write()

d = Diagram("215-q11-replay-with-inference", "Q11 · A replay reuses the recorded output of the model", 1000, 320)
chain(d, 80, [("<b>Input</b>", "ext"), "<b>Model</b>", ("<b>Recorded output</b><br>with the model version", "soft"), "<b>Effect</b>"], w=190, h=64, gap=53)
d.box("rp", "<b>Replay</b>", 40, 220, 190, 60, "accent")
d.box("n", "Asking the model again is a new decision", 283, 300, 300, 16, "text")
elbow(d, "rp", "c2", "reuses", yb=128, mid=500, **ASYNC)
d.edge("rp", "c1", "never asks again", via=[(230, 265), (378, 265), (378, 144)], **NO)
d.write()

d = Diagram("216-q12-delegated-identity", "Q12 · Which identity arrives at the end of a chain of delegations", 1000, 260)
chain(d, 80, [("<b>A customer</b>", "ext"), "<b>An agent</b><br>acts for the customer", "<b>A second agent</b><br>acts for the first", ("<b>Entry</b><br>who is asking?", "accent")],
      w=190, h=64, gap=53)
d.box("pos", "<b>Position today</b> · each call carries the agent and the person it acts for; the model has no principle on identity", 40, 185, 920, 46, "soft")
d.write()

d = Diagram("217-q13-model-services", "Q13 · A model service as a declared access, or behind a shared component", 1000, 300)
d.box("a", "<b>A component</b>", 40, 75, 200, 60)
d.box("ms1", "<b>Model service</b>", 760, 75, 200, 60, "ext")
horiz(d, "a", "ms1", "today, a declared access with a quota")
d.box("b", "<b>Several components</b>", 40, 195, 200, 60)
d.box("sh", "<b>A shared inference component?</b><br>quotas per caller, one place to change provider", 330, 190, 340, 70, "soft")
d.box("ms2", "<b>Model service</b>", 760, 195, 200, 60, "ext")
horiz(d, "b", "sh", **ASYNC)
horiz(d, "sh", "ms2", **ASYNC)
d.write()

# ---------------------------------------------------------------- conformance checklist

d = Diagram("218-when-to-review", "Four moments for a review, each with its scope", 1000, 220)
chain(d, 80, [("<b>First production</b><br>every question", "accent"), "<b>Breaking change, new trigger</b><br>the questions on what changes",
              "<b>Review date of a derogation</b><br>the question it covers", "<b>Periodically, critical chains</b><br>questions 15 to 17"], w=206, h=70, gap=32)
d.write()

d = Diagram("219-who-answers-a-question", "A question a tool can answer is answered by the tool", 1000, 300)
d.box("q", "<b>A question</b><br>of the checklist", 40, 125, 180, 64, "ext")
d.box("t", "<b>Automatic check</b><br>the catalog, the pipeline", 400, 65, 300, 56, "accent")
d.box("r", "<b>Review</b><br>the questions that need judgment", 400, 130, 300, 56)
d.box("o", "<b>Observation</b><br>the observed map, in production", 400, 195, 300, 56, "soft")
for k in ("t", "r", "o"):
    elbow(d, "q", k, ya=157)
d.box("n", "Over time, the share answered by tools grows", 740, 78, 220, 40, "text")
d.write()
