"""Diagrams 290 and above: the sections of the case studies, of the field note page and of the contributing pages.
With RMIA_MANIFEST set to a path, also writes the list of diagrams with the page and heading each one illustrates."""
import json
import math
import os

import drawing
from drawing import BLUE, INK, RED, Diagram

drawing.KIND["fail"] = drawing.FONT + f"fillColor=#fff1f1;strokeColor={RED};fontColor={INK};dashed=1;"
drawing.KIND["life"] = drawing.FONT + "fillColor=#c6c6c6;strokeColor=none;"
drawing.KIND["step"] = drawing.FONT + f"fillColor=#ffffff;strokeColor=#8d8d8d;fontColor={INK};fontSize=11;"
drawing.KIND["time"] = drawing.FONT + "fillColor=none;strokeColor=none;fontColor=#525252;align=right;fontSize=11;"
drawing.KIND["note"] = drawing.FONT + f"fillColor=none;strokeColor=none;fontColor={INK};align=center;"
drawing.KIND["row"] = drawing.FONT + f"fillColor=#ffffff;strokeColor=#8d8d8d;fontColor={INK};align=left;spacingLeft=8;fontSize=11;"

CS = "case-studies/"
MANIFEST = []
count = 289


def L(title, sub=""):
    return f"<b>{title}</b>" + (f"<br>{sub}" if sub else "")


def new(slug, title, w, h, page, head, pos="end"):
    global count
    count += 1
    name = f"{count}-{slug}"
    MANIFEST.append({"name": name, "page": page, "head": head, "pos": pos, "alt": title})
    return Diagram(name, title, w, h)


def cards(slug, title, items, page, head, pos="end", w=900, bh=84, kind="fail", cols=None):
    cols = cols or len(items)
    gap = 20
    bw = (w - 40 - gap * (cols - 1)) / cols
    rows = math.ceil(len(items) / cols)
    d = new(slug, title, w, 60 + rows * (bh + gap), page, head, pos)
    for i, item in enumerate(items):
        label, k = item if isinstance(item, tuple) else (item, kind)
        d.box(f"c{i}", label, 20 + (i % cols) * (bw + gap), 60 + (i // cols) * (bh + gap), bw, bh, k)
    d.write()


def chain(slug, title, items, page, head, pos="end", w=940, labels=None, red=(), blue=(), bh=80):
    n = len(items)
    gap = 96 if labels else 50
    bw = (w - 40 - gap * (n - 1)) / n
    d = new(slug, title, w, 60 + bh + 30, page, head, pos)
    for i, (label, kind) in enumerate(items):
        d.box(f"b{i}", label, 20 + i * (bw + gap), 60, bw, bh, kind)
        if i:
            style = dict(color=RED, dashed=True) if i in red else dict(color=BLUE, dashed=True) if i in blue else {}
            d.edge(f"b{i - 1}", f"b{i}", labels[i - 1] if labels else "", **style)
    d.write()


def versus(slug, title, aside, chosen, page, head, pos="end", w=900):
    """Two panels: the alternative set aside, in red, above the design chosen."""
    d = new(slug, title, w, 60 + 2 * 170 + 20, page, head, pos)
    for p, (side, name) in enumerate(((aside, "Set aside"), (chosen, "Chosen"))):
        py = 60 + p * 180
        d.box(f"p{p}", name, 20, py, w - 40, 160, "layer")
        boxes = side["boxes"]
        n = len(boxes)
        labels = side.get("labels")
        gap = 110 if labels else 60
        bw = (w - 100 - gap * (n - 1)) / n
        for i, (label, kind) in enumerate(boxes):
            d.box(f"p{p}b{i}", label, 50 + i * (bw + gap), py + 34, bw, 70, kind)
        edges = side.get("edges") or [(i, i + 1, labels[i] if labels else "", "") for i in range(n - 1)]
        for a, b, label, style in edges:
            opts = dict(color=RED, dashed=True) if p == 0 and style != "ink" else dict(color=BLUE, dashed=True) if style == "blue" else {}
            d.edge(f"p{p}b{a}", f"p{p}b{b}", label, **opts)
        d.box(f"p{p}n", side["note"], 50, py + 114, w - 100, 34, "note")
    d.write()


def seq(slug, title, lanes, msgs, page, head, pos="top", lane_w=150, gap=30, times=False):
    """A sequence over time: one lane per component, one row per message or local step.
    With a "kafka" lane, an event goes in two rows: published to its topic, then consumed."""
    if any(key == "kafka" for key, *_ in lanes):
        routed = []
        for msg in msgs:
            a, b, label, style = msg[:4]
            if style == "e" and a != b and "kafka" not in (a, b):
                routed.append((a, "kafka", label, "e", *msg[4:]))
                routed.append(("kafka", b, "consumed", "e"))
            else:
                routed.append(msg)
        msgs = routed
    tx = 96 if times else 20
    pitch = lane_w + gap
    w = tx + len(lanes) * pitch - gap + 20
    y0, hh, step = 60, 44, 44
    height = y0 + hh + 34 + len(msgs) * step
    d = new(slug, title, w, height, page, head, pos)
    cx = {}
    for i, (key, label, kind) in enumerate(lanes):
        x = tx + i * pitch
        d.box(key, label, x, y0, lane_w, hh, kind)
        cx[key] = x + lane_w / 2
        d.box(key + "_l", "", cx[key] - 2, y0 + hh, 4, height - y0 - hh - 16, "life")
    y = y0 + hh + 34
    for k, msg in enumerate(msgs):
        a, b, label, style = msg[:4]
        if len(msg) > 4:
            d.box(f"t{k}", msg[4], 6, y - 10, tx - 16, 20, "time")
        if a == b:
            bw = lane_w + 24
            d.box(f"s{k}", label, cx[a] - bw / 2, y - 15, bw, 30, "fail" if style == "r" else "step")
        else:
            sign = 1 if cx[b] > cx[a] else -1
            opts = dict(color=BLUE, dashed=True) if style == "e" else dict(color=RED, dashed=True) if style == "r" else {}
            d.edge(a + "_l", b + "_l", label, via=[(cx[a] + 2 * sign, y), (cx[b] - 2 * sign, y)], straight=True, **opts)
        y += step
    d.write()


def owners(slug, title, groups, page, head, pos="end", w=900, rw=260, mid=150):
    """Rows of things on the left, each linked to the one who owns, decides or receives it."""
    lw = w - 40 - rw - mid
    rh, rgap, ggap = 46, 12, 24
    total = sum(len(g[2]) * (rh + rgap) - rgap + ggap for g in groups) - ggap
    d = new(slug, title, w, 60 + total + 24, page, head, pos)
    y = 60
    for g, (owner, kind, things) in enumerate(groups):
        gh = len(things) * (rh + rgap) - rgap
        d.box(f"o{g}", owner, 20 + lw + mid, y, rw, gh, kind)
        for t, (thing, verb) in enumerate(things):
            ty = y + t * (rh + rgap)
            d.box(f"o{g}t{t}", thing, 20, ty, lw, rh, "box")
            d.edge(f"o{g}t{t}", f"o{g}", verb, via=[(20 + lw, ty + rh / 2), (20 + lw + mid, ty + rh / 2)], straight=True)
        y += gh + ggap
    d.write()


def sheet(d, key, x, y, w, title, rows, rh=24):
    d.box(key, f"<b>{title}</b>", x, y, w, 30, "soft")
    for i, row in enumerate(rows):
        d.box(f"{key}r{i}", row, x, y + 30 + i * rh, w, rh, "row")


# ---------------------------------------------------------------- Monthly billing close
P = CS + "monthly-billing-close.md"

d = new("billing-situation", "The close runs at night, inside the window the ERP owner grants", 900, 300, P, "The situation")
d.box("fin", L("Finance department", "business owner, closes the month"), 20, 70, 200, 64)
d.box("close", L("Monthly close", "first day, 2 a.m.; tens of thousands of lines, one invoice per customer"), 300, 60, 260, 84, "accent")
d.box("erp", L("ERP", "heavy work at night only"), 680, 55, 190, 94, "db")
d.box("msg", L("Messaging system", "sends each invoice"), 300, 210, 260, 60)
d.box("cust", L("Customers"), 680, 210, 190, 60, "ext")
d.edge("fin", "close", "decides the date")
d.edge("close", "erp", "2 a.m. to 5 a.m.")
d.edge("close", "msg", "invoices issued", color=BLUE, dashed=True)
d.edge("msg", "cust")
d.write()

chain("billing-naive-close", "A close written as one job in the connector breaks at four places", [
    (L("Schedule hidden in the connector", "finance cannot see it or move it"), "fail"),
    (L("One call of several minutes", "times out, is retried, extracts twice"), "fail"),
    (L("A month in one message", "does not fit in a Kafka message"), "fail"),
    (L("Stop at the first error", "a restart invoices twice"), "fail"),
], P, "What makes it difficult", red=(1, 2, 3), w=960)

seq("billing-sequence", "The close over the night, from the schedule to the report", [
    ("flow", L("billing-flow"), "accent"), ("kafka", L("Kafka cluster", "topics"), "topic"), ("cnx", L("cnx-erp"), "box"), ("erp", L("ERP"), "ext"),
    ("msg", L("cnx-messaging"), "box"),
], [
    ("flow", "flow", "schedule fires, one instance", "s", "2:00 a.m."),
    ("flow", "cnx", "erp.extraction.requested", "e"),
    ("cnx", "erp", "extracts the month", "s"),
    ("cnx", "cnx", "writes the file to storage", "s"),
    ("cnx", "flow", "erp.extraction.ready", "e", "by 3:00 a.m."),
    ("flow", "flow", "reads as a stream, groups", "s"),
    ("flow", "cnx", "create invoice, with key", "s"),
    ("cnx", "erp", "at the agreed rate", "s"),
    ("flow", "msg", "billing.invoice.issued", "e"),
    ("flow", "kafka", "billing.close.finished", "e", "by 5:00 a.m."),
], P, "Walking through the chain", times=True, lane_w=170, gap=60)

versus("billing-extraction-decision", "The extraction is a command and an event, never a call of several minutes", {
    "boxes": [(L("billing-flow", "holds a connection open"), "box"), (L("Extraction service", "answers after minutes"), "fail")],
    "labels": ["synchronous call"],
    "note": "The call times out and is retried, and the extraction runs twice.",
}, {
    "boxes": [(L("billing-flow", "sends, then waits with a deadline"), "accent"), (L("cnx-erp", "extracts, stores the file"), "box"), (L("billing-flow", "reads the file by its reference"), "accent")],
    "labels": ["command", "event"],
    "edges": [(0, 1, "command", "blue"), (1, 2, "event", "blue")],
    "note": "An interruption loses nothing, and a late event raises an alert at 3 a.m.",
}, P, "Design decisions")

chain("billing-restart", "A stop at 3:40 a.m. resumes without a second invoice", [
    (L("Close running", "each invoice carries the key customer + period"), "box"),
    (L("The flow stops", "3:40 a.m."), "fail"),
    (L("Restart", "by the on-call engineer"), "box"),
    (L("Invoices already created", "recognized by their key, returned as they are"), "accent"),
    (L("Close finished", "before 5 a.m."), "box"),
], P, "When something goes wrong", red=(1,), w=1000)

owners("billing-governance", "Who decides what in the monthly close", [
    (L("Finance department", "business owner"), "accent", [("Date and time zone of the close", "decides"), ("Report of rejected customers", "receives")]),
    (L("Owner of the ERP"), "box", [("Window 2 a.m. to 5 a.m. and maximum rate", "sets")]),
    (L("Billing team, on call"), "box", [("Absence alert at 2:15, end-of-window alert at 5:00", "receives")]),
    (L("Catalog", "one change"), "soft", [("Flow, command, events and access to cnx-erp", "declared in")]),
], P, "Governance applied")

# ---------------------------------------------------------------- EDI orders from a distributor
P = CS + "edi-orders-from-a-distributor.md"

d = new("edi-situation", "Three exchanges with one distributor, each with its deadline", 900, 290, P, "The situation")
d.box("dist", L("Distributor", "sends orders, receives responses"), 20, 60, 220, 200, "ext")
d.box("org", L("The organization", "each order created once in the ERP"), 640, 60, 240, 130, "accent")
d.box("adm", L("Sales administration", "business owner"), 640, 210, 240, 50)
d.edge("dist", "org", "1 ORDERS files, the last before 10 a.m.", via=[(240, 90), (640, 90)], straight=True)
d.edge("org", "dist", "2 ORDRSP, accepted and refused lines", via=[(640, 130), (240, 130)], straight=True)
d.edge("dist", "org", "3 acknowledgment, within 2 hours", via=[(240, 170), (640, 170)], straight=True)
d.write()

cards("edi-file-risks", "Four ways a partner file goes wrong without raising an error", [
    L("Read before it is complete", "a truncated batch looks valid"),
    L("Dropped twice", "orders created twice are shipped twice"),
    L("One bad line", "rejecting the file holds up every other order"),
    L("No file at all", "nothing fails, and a buyer calls"),
], P, "What makes it difficult", w=960)

seq("edi-sequence", "From the file to the acknowledgment, message by message", [
    ("dist", L("Distributor"), "ext"), ("entry", L("edi-gateway"), "box"), ("kafka", L("Kafka cluster", "topics"), "topic"), ("flow", L("edi-sales-flow"), "accent"),
    ("erp", L("cnx-erp"), "box"), ("out", L("cnx-distributor"), "box"),
], [
    ("dist", "entry", "ORDERS file and its marker", "s"),
    ("entry", "entry", "fingerprint, duplicate, store", "s"),
    ("entry", "flow", "edi.orders.received", "e"),
    ("flow", "flow", "checks items on its copy", "s"),
    ("flow", "erp", "create order, with key", "s"),
    ("flow", "out", "distributor.response.to-send", "e"),
    ("out", "dist", "ORDRSP dropped at the distributor", "s"),
    ("flow", "flow", "records the wait, 2 hours", "s"),
    ("dist", "entry", "acknowledgment file", "s"),
    ("entry", "flow", "acknowledgment", "e"),
    ("flow", "flow", "closes the wait", "s"),
], P, "Walking through the chain", lane_w=160, gap=60)

versus("edi-two-components", "The distributor gets an entry for what it sends and a connector for what it receives", {
    "boxes": [(L("Distributor"), "ext"), (L("One distributor component", "reads the orders and writes the responses"), "fail")],
    "edges": [(0, 1, "both ways", "")],
    "note": "Two directions, two triggers and two sets of credentials in one component.",
}, {
    "boxes": [(L("edi-gateway", "reads, with the incoming credentials"), "box"), (L("edi-sales-flow", "decides"), "accent"), (L("cnx-distributor", "writes, with the outgoing credentials"), "box")],
    "edges": [(0, 1, "orders", "blue"), (1, 2, "response", "blue")],
    "note": "Each direction has its trigger, its contract and its credentials.",
}, P, "Design decisions")

chain("edi-lost-acknowledgment", "A response that is never acknowledged is noticed after two hours", [
    (L("ORDRSP dropped", "at the distributor"), "box"),
    (L("Wait recorded", "owner, deadline of 2 hours"), "accent"),
    (L("No acknowledgment", "nothing fails"), "fail"),
    (L("The wait expires", "alert to sales administration"), "box"),
    (L("New sending", "planned at expiry"), "box"),
], P, "When something goes wrong", red=(2,), w=1000)

owners("edi-governance", "Who holds what in the exchange with the distributor", [
    (L("Sales administration", "business owner"), "accent", [("Absence alert when no file has arrived at 10 a.m.", "receives"), ("Alert when no acknowledgment comes in 2 hours", "receives")]),
    (L("Design authority", "the platform team carries it out"), "box", [("Network path toward the server of the distributor", "decides")]),
    (L("edi-gateway alone"), "box", [("Incoming credentials", "readable by")]),
    (L("cnx-distributor alone"), "box", [("Outgoing credentials", "readable by")]),
], P, "Governance applied")

# ---------------------------------------------------------------- ERP prices with an effective date
P = CS + "erp-prices-with-an-effective-date.md"

d = new("prices-situation", "A price entered once must apply on every channel at the same moment", 900, 280, P, "The situation")
d.box("buy", L("Buyers", "decide prices weeks in advance"), 20, 110, 200, 64)
d.box("erp", L("ERP", "price and effective date; source of truth"), 320, 95, 210, 100, "db")
d.box("web", L("Web shop", "shows and charges the price"), 660, 70, 220, 60)
d.box("till", L("Tills of every store", "charge the price"), 660, 170, 220, 60)
d.box("note", "On the effective date, at midnight, both channels change together.", 560, 240, 330, 30, "note")
d.edge("buy", "erp", "enter")
d.edge("erp", "web", via=[(530, 120), (600, 120), (600, 100), (660, 100)], color=BLUE, dashed=True)
d.edge("erp", "till", via=[(530, 170), (600, 170), (600, 200), (660, 200)], color=BLUE, dashed=True)
d.write()

d = new("prices-weeks-apart", "The price is entered weeks before it applies, and something must hold it in between", 900, 250, P, "What makes it difficult")
d.box("a", L("Weeks before", "a buyer enters 12.90 from the first of next month"), 20, 60, 240, 70)
d.box("b", L("In between", "the buyer may cancel the price"), 330, 60, 240, 70, "fail")
d.box("c", L("Effective date, midnight", "the price applies on the web shop and at the tills"), 640, 60, 240, 70, "accent")
d.box("hold", L("The planned price is held outside the connector", "it survives restarts, and choosing the applicable price stays a business rule"), 20, 170, 860, 56, "soft")
d.edge("a", "b")
d.edge("b", "c")
d.write()

seq("prices-sequence", "A planned price from its entry in the ERP to the nightly check", [
    ("erp", L("ERP"), "ext"), ("cnx", L("cnx-erp"), "box"), ("kafka", L("Kafka cluster", "topics"), "topic"), ("flow", L("pricing-flow"), "accent"),
    ("cat", L("catalog-flow"), "box"), ("till", L("cnx-tills"), "box"),
], [
    ("erp", "cnx", "change of the price table", "s", "weeks before"),
    ("cnx", "flow", "erp.price.planned, full state", "e"),
    ("flow", "flow", "records a wait until the date", "s"),
    ("flow", "flow", "activates the prices due", "s", "midnight"),
    ("flow", "kafka", "pricing.price.active", "e"),
    ("kafka", "cat", "consumed", "e"),
    ("kafka", "till", "consumed", "e"),
    ("flow", "flow", "compares ERP, published, tills", "s", "every night"),
    ("flow", "kafka", "pricing.gap.detected if a gap", "e"),
], P, "Walking through the chain", times=True, lane_w=160, gap=60)

versus("prices-who-decides", "The connector publishes every planned price, and the pricing flow decides which one applies", {
    "boxes": [(L("ERP"), "ext"), (L("cnx-erp", "publishes only the prices of the day"), "fail"), (L("Web shop and tills"), "box")],
    "note": "The connector carries a business decision, and changing the rule means changing the connector.",
}, {
    "boxes": [(L("cnx-erp", "publishes every planned price"), "box"), (L("pricing-flow", "holds the wait, activates at midnight"), "accent"), (L("Web shop and tills", "apply what is published"), "box")],
    "edges": [(0, 1, "planned", "blue"), (1, 2, "active", "blue")],
    "note": "One decision, made once, in the domain that owns prices.",
}, P, "Design decisions")

chain("prices-lost-event", "A lost event is caught by the nightly reconciliation", [
    (L("pricing.price.active", "published at midnight"), "soft"),
    (L("Event lost", "before the tills"), "fail"),
    (L("Web shop and tills disagree", "no error anywhere"), "fail"),
    (L("Nightly reconciliation", "three lists compared"), "accent"),
    (L("pricing.gap.detected", "alert to the pricing team"), "box"),
], P, "When something goes wrong", red=(1, 2), w=1000)

owners("prices-governance", "Who owns what in the activation of prices", [
    (L("Pricing team", "owner of pricing-flow"), "accent", [("Topic pricing.price.active", "sole producer"), ("Read access of the web shop and of the tills", "approves"), ("Absence alert at 12:15 a.m.", "receives")]),
    (L("Catalog"), "soft", [("Time zone of the activation, one schedule per time zone", "declared in")]),
], P, "Governance applied")

# ---------------------------------------------------------------- Web order capture
P = CS + "web-order-capture.md"

d = new("web-situation", "The customer waits for the ERP and never for the warehouse", 900, 270, P, "The situation")
d.box("cust", L("Customer", "waits on the confirmation page"), 20, 100, 190, 64, "ext")
d.box("shop", L("Web shop", "sends the confirmed basket"), 280, 100, 190, 64)
d.box("erp", L("ERP", "stock checked, order created"), 640, 55, 220, 90, "db")
d.box("wms", L("WMS", "prepares the parcel afterwards"), 640, 170, 220, 80, "db")
d.edge("cust", "shop")
d.edge("shop", "erp", "before the answer", via=[(470, 115), (540, 115), (540, 100), (640, 100)])
d.edge("shop", "wms", "after the answer", via=[(470, 150), (540, 150), (540, 210), (640, 210)], color=BLUE, dashed=True)
d.write()

chain("web-double-order", "A timeout retried as it is creates two orders", [
    (L("Create order", "sent to the ERP"), "box"),
    (L("The ERP answers slowly", "the call times out"), "fail"),
    (L("The call is retried", "with no key to recognize it"), "fail"),
    (L("Two orders", "for one basket"), "fail"),
], P, "What makes it difficult", red=(1, 2, 3))

seq("web-sequence", "Three synchronous hops for the customer, one event for the warehouse", [
    ("shop", L("Web shop"), "ext"), ("entry", L("web-api"), "box"), ("flow", L("sales-flow"), "accent"),
    ("cnx", L("cnx-erp"), "box"), ("erp", L("ERP"), "ext"), ("kafka", L("Kafka cluster", "topics"), "topic"), ("wms", L("cnx-wms"), "box"),
], [
    ("shop", "entry", "confirmed basket", "s"),
    ("entry", "entry", "validates, sets the identifier", "s"),
    ("entry", "flow", "Order", "s"),
    ("flow", "cnx", "read stock", "s"),
    ("cnx", "erp", "live read", "s"),
    ("flow", "cnx", "create order, with key", "s"),
    ("cnx", "erp", "create", "s"),
    ("flow", "kafka", "sales.order.created", "e"),
    ("flow", "shop", "order confirmed", "s"),
    ("kafka", "wms", "at its own pace", "e"),
    ("wms", "wms", "creates the preparation", "s"),
], P, "Walking through the chain", lane_w=136, gap=24)

versus("web-sync-async", "Synchronous where the customer waits, an event everywhere else", {
    "boxes": [(L("sales-flow"), "box"), (L("cnx-erp", "stock and order"), "box"), (L("cnx-wms", "called before the answer"), "fail")],
    "labels": ["call", "call"],
    "note": "The customer waits for the warehouse, and a WMS outage stops sales.",
}, {
    "boxes": [(L("cnx-erp", "stock and order"), "box"), (L("sales-flow", "answers the customer"), "accent"), (L("cnx-wms", "prepares at its own pace"), "box")],
    "edges": [(1, 0, "calls", "ink"), (1, 2, "event", "blue")],
    "note": "If the WMS is down, the event waits in its Kafka topic and the order is taken anyway.",
}, P, "Design decisions")

chain("web-wms-down", "The WMS is down and the order is taken anyway", [
    (L("Order confirmed", "sales.order.created published"), "box"),
    (L("WMS down", "for maintenance"), "fail"),
    (L("The event waits", "in the topic sales.order.created"), "topic"),
    (L("The WMS returns", "cnx-wms creates the preparation"), "box"),
], P, "When something goes wrong", blue=(1, 2, 3))

owners("web-governance", "Who approves the accesses of the web order chain", [
    (L("Owner of cnx-erp"), "box", [("sales-flow added to read stock and to create order", "approves")]),
    (L("Sales team", "owner of the topic"), "accent", [("Topic sales.order.created and its schema", "declares"), ("Read access of the warehouse team", "approves"), ("Class 1 alerts and priority replay", "on call for")]),
], P, "Governance applied")

# ---------------------------------------------------------------- Shared item master
P = CS + "shared-item-master.md"

cards("item-three-readers", "Three consumers read the same items in three ways, and the ERP team sees none of them", [
    L("Web shop", "one call per product page; the ERP load follows the traffic"),
    L("Warehouse", "a nightly extraction; items of the day unknown until the next night"),
    L("Reporting", "direct reads of the database; a change of tables breaks the reports"),
], P, "The situation before", w=900)

versus("item-full-fact", "An event that carries the complete item keeps consumers away from the ERP", {
    "boxes": [(L("cnx-erp", "publishes item 4711 changed"), "box"), (L("Each consumer", "calls the ERP back"), "fail"), (L("ERP", "the load is back"), "fail")],
    "labels": ["notification", "read"],
    "note": "A notification sends every consumer back to the source.",
}, {
    "boxes": [(L("cnx-erp", "publishes the complete item"), "accent"), (L("Each consumer", "updates its copy"), "box"), (L("Local copy", "serves every read"), "box")],
    "edges": [(0, 1, "erp.item.changed", "blue"), (1, 2, "", "ink")],
    "note": "The load of the ERP no longer depends on the number of consumers.",
}, P, "What makes it difficult")

chain("item-moving-a-consumer", "A consumer moves from the ERP to its copy in five stages", [
    (L("Direct read", "of the ERP, as before"), "fail"),
    (L("Copy initialized", "compacted stream or initial extraction"), "box"),
    (L("Copy follows", "erp.item.changed"), "soft"),
    (L("Reads served", "by the copy"), "accent"),
    (L("Direct access withdrawn", "one line less in the catalog list"), "box"),
], P, "Walking through the change", w=1000)

seq("item-new-consumer", "A new consumer is served without any work on the side of the ERP", [
    ("rep", L("Reporting"), "accent"), ("cat", L("Catalog"), "soft"), ("own", L("ERP team"), "box"), ("kafka", L("Kafka cluster", "topics"), "topic"), ("cnx", L("cnx-erp"), "box"),
], [
    ("rep", "cat", "finds the stream", "s"),
    ("rep", "own", "asks for read access, with volume and sensitivity", "s"),
    ("own", "rep", "approves, develops nothing", "s"),
    ("rep", "rep", "initializes its copy", "s"),
    ("cnx", "kafka", "erp.item.changed", "e"),
    ("kafka", "rep", "read from the start", "e"),
], P, "Walking through the change", pos="end", lane_w=170, gap=40)

versus("item-read-only-copies", "A copy is derived from the stream and never becomes a second source", {
    "boxes": [(L("erp.item.changed"), "soft"), (L("Copy of reporting", "enriched locally"), "fail"), (L("Private stream", "republished to others"), "fail")],
    "note": "Two sources of truth end up disagreeing.",
}, {
    "boxes": [(L("ERP", "the master"), "ext"), (L("cnx-erp", "the one producer"), "accent"), (L("Copies", "read-only, one per consumer"), "box")],
    "edges": [(0, 1, "", "ink"), (1, 2, "erp.item.changed", "blue")],
    "note": "A consumer that needs a field asks the owner of the schema for it.",
}, P, "Design decisions")

chain("item-consumer-outage", "A consumer down for a day resumes from where it stopped", [
    (L("The consumer stops", "for a day"), "fail"),
    (L("The stream keeps the events", "its retention covers the outage"), "soft"),
    (L("The consumer restarts", "from its last position"), "box"),
    (L("The copy is up to date", "the reconciliation confirms it"), "box"),
], P, "When something goes wrong", blue=(1, 2))

owners("item-owners", "Who owns each part of the shared item master", [
    (L("ERP team"), "accent", [("The ERP and its tables", "owns"), ("cnx-erp and the stream erp.item.changed", "owns"), ("Read access asked by a consumer", "approves")]),
    (L("Product domain", "under the design authority"), "box", [("Schema of Item in the published language", "owns")]),
    (L("Each consumer"), "box", [("Its local copy, read-only", "keeps")]),
], P, "Governance applied")

# ---------------------------------------------------------------- Onboarding a new carrier
P = CS + "onboarding-a-carrier.md"

d = new("carrier-situation", "A new carrier sends a file every hour, and two teams want to show where each parcel is", 900, 250, P, "The situation")
d.box("car", L("New carrier", "hourly file, in its own format"), 20, 100, 200, 70, "ext")
d.box("log", L("Logistics domain", "ShipmentTracking, a new schema"), 320, 95, 240, 80, "accent")
d.box("cs", L("Customer service"), 680, 70, 200, 54)
d.box("web", L("Web shop"), 680, 150, 200, 54)
d.edge("car", "log", "fetched")
d.edge("log", "cs", via=[(560, 115), (620, 115), (620, 97), (680, 97)], color=BLUE, dashed=True)
d.edge("log", "web", via=[(560, 155), (620, 155), (620, 177), (680, 177)], color=BLUE, dashed=True)
d.write()

versus("carrier-format-leak", "The format of the carrier stops at the entry", {
    "boxes": [(L("Carrier file"), "ext"), (L("Published as it is"), "fail"), (L("Every consumer", "learns the carrier format"), "fail")],
    "note": "Changing carrier means changing every consumer.",
}, {
    "boxes": [(L("Carrier file"), "ext"), (L("edi-gateway", "translates once"), "accent"), (L("Consumers", "read ShipmentTracking"), "box")],
    "edges": [(0, 1, "", "ink"), (1, 2, "logistics.shipment.tracked", "blue")],
    "note": "A change of format by the carrier touches the translation in the entry and nothing else.",
}, P, "What makes it difficult")

seq("carrier-sequence", "The hourly fetch, from the credential to the event", [
    ("cons", L("Consumers"), "box"), ("kafka", L("Kafka cluster", "topics"), "topic"), ("entry", L("edi-gateway"), "accent"), ("vault", L("Vault"), "box"),
    ("gw", L("Outgoing gateway"), "box"), ("car", L("Carrier server"), "ext"),
], [
    ("entry", "entry", "hourly fetch, declared window", "s"),
    ("entry", "vault", "reads the credential", "s"),
    ("entry", "gw", "fetch the file", "s"),
    ("gw", "car", "the one path allowed", "s"),
    ("entry", "entry", "fingerprint, translation", "s"),
    ("entry", "cons", "logistics.shipment.tracked", "e"),
], P, "Walking through the change", lane_w=160, gap=60)

d = new("carrier-second-profile", "A second carrier with the same standard format is a new profile of the entry", 900, 250, P, "Walking through the change", "end")
d.box("a", L("Carrier A", "profile in the configuration"), 20, 60, 220, 60, "ext")
d.box("b", L("Carrier B", "a new profile, no new code"), 20, 160, 220, 60, "ext")
d.box("entry", L("edi-gateway", "file-server building block, one translation"), 340, 100, 240, 80, "accent")
d.box("sch", L("ShipmentTracking", "one meaning per status"), 680, 110, 200, 60, "soft")
d.edge("a", "entry", via=[(240, 90), (290, 90), (290, 125), (340, 125)])
d.edge("b", "entry", via=[(240, 190), (290, 190), (290, 155), (340, 155)])
d.edge("entry", "sch", color=BLUE, dashed=True)
d.write()

versus("carrier-entry-or-connector", "The carrier sends and receives nothing, so it gets a source in an entry", {
    "boxes": [(L("Carrier server"), "ext"), (L("New connector", "written for this carrier"), "fail")],
    "note": "A connector protects a system the organization writes to, and nothing is written to the carrier.",
}, {
    "boxes": [(L("Carrier server"), "ext"), (L("edi-gateway", "a new source, from an existing block"), "accent"), (L("Tracking events"), "soft")],
    "edges": [(0, 1, "hourly file", "ink"), (1, 2, "", "blue")],
    "note": "Fetching at intervals is the pace of acquisition, and it belongs to the entry.",
}, P, "Design decisions")

chain("carrier-absence", "Two hours without a file raise an alert to the logistics team", [
    (L("Hourly file", "declared with its window"), "box"),
    (L("No file", "first hour"), "box"),
    (L("No file", "second hour, in working hours"), "fail"),
    (L("Absence alert", "to the logistics team"), "accent"),
], P, "When something goes wrong", red=(2,))

owners("carrier-governance", "Who decides what when a carrier is added", [
    (L("Design authority"), "accent", [("Schema ShipmentTracking, before publication", "reviews"), ("Outgoing path toward the server of the carrier", "decides")]),
    (L("Platform team"), "box", [("Opening of the path through the controlled gateway", "carries out")]),
    (L("edi-gateway alone"), "box", [("Credential of the carrier, in the vault", "readable by")]),
    (L("Logistics team"), "box", [("Absence alert after two hours without a file", "receives")]),
], P, "Governance applied")

# ---------------------------------------------------------------- A direct access request that was refused
P = CS + "refused-direct-access.md"

d = new("refused-situation", "A small service reaches for the ERP database with a borrowed account", 900, 220, P, "The situation")
d.box("mkt", L("Marketing team", "a campaign with a date"), 20, 80, 200, 70)
d.box("svc", L("Marketing service", "account of an old reporting tool"), 320, 80, 230, 70, "fail")
d.box("erp", L("ERP database", "customers and their purchases"), 680, 65, 200, 100, "db")
d.edge("mkt", "svc", "deploys")
d.edge("svc", "erp", "direct query", color=RED, dashed=True)
d.write()

cards("refused-risks", "Five risks behind a read that looks harmless", [
    L("Load", "queries on the production database at unplanned times"),
    L("Coupling", "the next upgrade of the ERP breaks the service"),
    L("Visibility", "the ERP team does not know who reads"),
    L("Personal data", "leaves its domain without security"),
    L("Precedent", "the next team asks for the same"),
], P, "Why it is refused", w=1000, bh=96)

d = new("refused-locks", "Four independent locks refuse the connection before anyone has to say no", 940, 380, P, "What actually happens", "end")
d.box("svc", L("Marketing service", "borrowed account"), 20, 150, 190, 70, "fail")
LOCKS = ["Outgoing traffic closed by default", "Address of the ERP visible to its connectors only",
         "Single path out accepts the identity of cnx-erp only", "The ERP accepts one source address and one account"]
for i, text in enumerate(LOCKS):
    d.box(f"k{i}", f"<b>{i + 1}</b> · {text}", 330, 60 + i * 66, 370, 50)
    d.edge("svc", f"k{i}", "refused" if i == 0 else "", via=[(210, 164 + i * 14), (270, 164 + i * 14), (270, 85 + i * 66), (330, 85 + i * 66)], color=RED, dashed=True)
d.box("erp", L("ERP"), 790, 140, 130, 90, "db")
d.box("cnx", L("cnx-erp", "the declared access"), 20, 310, 190, 54, "accent")
d.edge("cnx", "erp", "the one path", via=[(210, 337), (855, 337), (855, 230)])
d.write()

seq("refused-timeline", "From the refused connection to the approved access", [
    ("mkt", L("Marketing"), "accent"), ("da", L("Design authority"), "box"), ("sec", L("Security"), "box"), ("own", L("Owner of the stream"), "box"),
], [
    ("mkt", "mkt", "connection refused by the locks", "r"),
    ("mkt", "da", "states the need and the date", "s"),
    ("da", "mkt", "proposes erp.customer.changed", "s"),
    ("da", "sec", "consults", "s"),
    ("sec", "own", "purpose checked, fields reduced", "s"),
    ("own", "mkt", "read access, recorded in the catalog", "s"),
    ("own", "own", "removes the borrowed account", "s"),
], P, "Timeline", pos="end", lane_w=180, gap=40)

versus("refused-alternative", "A refusal that comes with a working alternative keeps teams inside the rule", {
    "boxes": [(L("Request"), "box"), (L("Refused", "nothing offered"), "fail"), (L("The team bypasses the rule"), "fail")],
    "note": "A refusal that only says no pushes teams around the rule.",
}, {
    "boxes": [(L("The locks refuse"), "box"), (L("Alternative offered", "an existing stream, quickly"), "accent"), (L("Need served", "the ERP sees no new access"), "box")],
    "note": "Marketing keeps a copy fed by the stream, with the fields it needs.",
}, P, "What made it fast")

cards("refused-fast", "Three things were already in place when the request came", [
    (L("The stream existed", "and was listed in the catalog"), "soft"),
    (L("A standard change", "the access request has a known approver"), "box"),
    (L("Automatic locks", "no one had to find the borrowed account by chance"), "box"),
], P, "What made it fast", w=900, bh=76)

# ---------------------------------------------------------------- Replacing the ERP
P = CS + "erp-replacement.md"

cards("replacement-cost", "What the replacement of the ERP touches in three kinds of estate", [
    (L("Direct links", "every link that reads or writes the ERP, many undocumented"), "fail"),
    (L("Layers without single access", "every component that calls the ERP, found by searching"), "fail"),
    (L("Estate built on the model", "the connectors of the ERP"), "accent"),
], P, "What it would cost without the model", w=900)

chain("replacement-stages", "The replacement in five stages, from the catalog to the checks", [
    (L("Catalog", "who depends on each operation and stream"), "soft"),
    (L("Rewrite", "the connectors, behind the same contracts"), "accent"),
    (L("Contract tests", "of each consumer, on the new connector"), "box"),
    (L("Switch", "stock, then sales, then finance"), "box"),
    (L("Reconcile", "with tighter thresholds"), "box"),
], P, "Walking through the replacement", pos="top", w=1000)

d = new("replacement-switch", "Each domain is switched in turn, and each object keeps one access point", 900, 310, P, "Walking through the replacement", "end")
PHASES = ["Before", "Stock switched", "Sales switched", "Finance switched"]
DOMAINS = ["cnx-erp-stock", "cnx-erp-sales", "cnx-erp-finance"]
for c, phase in enumerate(PHASES):
    d.box(f"h{c}", f"<b>{phase}</b>", 200 + c * 172, 60, 156, 30, "note")
for r, domain in enumerate(DOMAINS):
    d.box(f"d{r}", f"<b>{domain}</b>", 20, 104 + r * 62, 160, 46, "box")
    for c in range(4):
        new_erp = c > r
        d.box(f"x{r}{c}", "new ERP" if new_erp else "old ERP", 200 + c * 172, 104 + r * 62, 156, 46, "accent" if new_erp else "ext")
d.write()

d = new("replacement-contract-tests", "Contract tests written by the consumers judge the rewritten connector", 900, 260, P, "Walking through the replacement", "end")
d.box("exp", L("Expectations of each consumer", "operations and streams it uses"), 20, 100, 220, 70)
d.box("tests", L("Contract tests", "run at every change of the connector"), 330, 100, 220, 70, "soft")
d.box("ok", L("All pass", "the connector can be switched"), 660, 60, 220, 60, "accent")
d.box("ko", L("One breaks", "fixed before anyone is affected"), 660, 160, 220, 60, "fail")
d.edge("exp", "tests")
d.edge("tests", "ok", via=[(550, 120), (600, 120), (600, 90), (660, 90)])
d.edge("tests", "ko", via=[(550, 150), (600, 150), (600, 190), (660, 190)], color=RED, dashed=True)
d.write()

cards("replacement-still-hard", "Three things the model does not make easy", [
    L("Meaning", "an amount with tax where it used to exclude it; tests of values are needed"),
    L("Data migration", "a project of its own, outside the model"),
    L("Historical direct accesses", "found through the inventory, then rewritten"),
], P, "Where it is still hard", w=900)

owners("replacement-governance", "Who is involved in the replacement, and who is only informed", [
    (L("ERP connector teams"), "accent", [("Rewriting and switching each connector, same contract", "do")]),
    (L("Their owners", "informed, with no development"), "box", [("Business flows, entries and event consumers", "unchanged for")]),
    (L("Catalog"), "soft", [("Scope of the non-regression tests", "given by")]),
], P, "Governance applied")

# ---------------------------------------------------------------- How to write a field note
P = "field-notes/how-to-write-a-field-note.md"

cards("note-purposes", "Five things a field note can show", [
    (L("A principle held", "under pressure"), "box"),
    (L("A principle cost", "more than it protected"), "fail"),
    (L("A principle is bypassed", "again and again"), "fail"),
    (L("An open question", "gets an answer"), "soft"),
    (L("A gap", "the model does not cover"), "accent"),
], P, "What a field note is for", w=1000, bh=70)

d = new("note-template", "A field note is a front matter and five short sections", 760, 300, P, "The template", "end")
sheet(d, "fm", 20, 60, 300, "Front matter", ["title, states the lesson", "description, one sentence", "principles, the identifiers concerned"], 28)
sheet(d, "bd", 380, 60, 360, "Body", ["1 · Context", "2 · What was tried", "3 · What happened, with figures", "4 · Principles involved", "5 · What the model should learn"], 34)
d.edge("fm", "bd")
d.write()

versus("note-example", "The example in one picture, retries at two levels and then at one", {
    "boxes": [(L("Flow"), "box"), (L("Mesh", "retries failed calls"), "fail"), (L("cnx-erp", "retries technical errors"), "fail"), (L("ERP", "stops answering"), "ext")],
    "note": "Retries at two levels multiply each other when the ERP slows down.",
}, {
    "boxes": [(L("Flow"), "box"), (L("Mesh", "no retry"), "box"), (L("cnx-erp", "the only level of retries"), "accent"), (L("ERP", "slows down, stays up"), "ext")],
    "note": "The same load causes a short slowdown and no outage.",
}, P, "An example of the form", w=960)

chain("note-acceptance", "The path of a field note from a file to the principle pages", [
    (L("A file", "in docs/field-notes/"), "box"),
    (L("Five sections", "and the front matter"), "box"),
    (L("Pull request"), "box"),
    (L("A maintainer checks", "form, no names, identifiers"), "accent"),
    (L("Merged", "linked from its principles"), "soft"),
], P, "How to submit a note", w=1000)

d = new("note-to-change", "Several notes that point the same way open a change to the model", 900, 290, P, "How a note changes the model")
d.box("open", L("Maintainers open a change", "the notes are its evidence"), 330, 110, 220, 80, "accent")
for i in range(3):
    d.box(f"n{i}", L(f"Field note {i + 1}", "same principle, same lesson"), 20, 60 + i * 72, 210, 56)
    d.edge(f"n{i}", "open", via=[(230, 88 + i * 72), (280, 88 + i * 72), (280, 150 + (i - 1) * 16), (330, 150 + (i - 1) * 16)])
OUT = ["A new hard case", "A new pattern", "A new case study", "A change of level"]
for i, text in enumerate(OUT):
    d.box(f"r{i}", f"<b>{text}</b>", 670, 60 + i * 54, 210, 40)
    d.edge("open", f"r{i}", via=[(550, 126 + i * 16), (610, 126 + i * 16), (610, 80 + i * 54), (670, 80 + i * 54)])
d.write()

# ---------------------------------------------------------------- Proposing a change to the model
P = "contributing/proposing-a-change.md"

owners("change-destinations", "Each kind of change has its place in the repository", [
    (L("docs/principles/"), "accent", [("A new hard case or a clarification", ""), ("A change of level, or a withdrawal", "")]),
    (L("docs/patterns/"), "box", [("A new integration pattern", "")]),
    (L("docs/case-studies/"), "box", [("A case study", "")]),
    (L("docs/field-notes/"), "box", [("A field note", "")]),
    (L("docs/reference-implementation/"), "box", [("A change of mechanism", "")]),
    (L("Any page"), "box", [("A small correction, with no issue", "")]),
], P, "Kinds of change", w=820, rw=280, mid=90)

owners("change-evidence", "What a change claims decides the evidence it needs", [
    (L("Measured costs on real chains", "against what was prevented"), "box", [("A principle costs more than it protects", "needs")]),
    (L("Derogations from registers", "and field notes"), "accent", [("A principle is regularly bypassed", "needs")]),
    (L("Several organizations", "solving it the same way"), "box", [("A pattern is missing", "needs")]),
    (L("Cases where the answer is clear", "and none where it fails"), "box", [("An open question can be closed", "needs")]),
], P, "Evidence", w=900, rw=300, mid=110)

d = new("change-identifiers", "An identifier is never changed and never reused", 900, 290, P, "Stability of identifiers")
d.box("pub", L("C1", "published"), 20, 130, 150, 60, "accent")
d.box("rew", L("C1", "reworded, same identifier"), 330, 60, 250, 56)
d.box("wit", L("C1 · withdrawn", "kept with the date and the reason"), 330, 204, 250, 56, "ext")
d.box("nev", L("Never given", "to another principle"), 700, 204, 180, 56, "fail")
d.box("new", L("A new principle", "takes the next free identifier, C6"), 620, 60, 260, 56, "soft")
d.edge("pub", "rew", "reworded", via=[(170, 145), (250, 145), (250, 88), (330, 88)])
d.edge("pub", "wit", "withdrawn", via=[(170, 175), (250, 175), (250, 232), (330, 232)])
d.edge("wit", "nev", color=RED, dashed=True)
d.write()

chain("change-two-weeks", "A change of level stays open for comments before it is merged", [
    (L("Pull request", "changes a level or withdraws a principle"), "box"),
    (L("Open for comments", "two weeks at least"), "soft"),
    (L("Maintainers decide", "merge or close, with the reason"), "accent"),
    (L("History", "the change and its issue are recorded"), "box"),
], P, "Decisions")

# ---------------------------------------------------------------- Writing and diagram style
P = "contributing/writing-and-diagram-style.md"

cards("style-normative-terms", "Three normative words and what each one costs to set aside", [
    (L("must", "mandatory; setting it aside takes a written derogation"), "accent"),
    (L("should", "expected; the design explains the other choice"), "soft"),
    (L("may", "allowed, never required"), "box"),
], P, "Normative terms", w=900, bh=70)

d = new("style-page-templates", "Each kind of page has its outline", 1000, 330, P, "Page templates")
TEMPLATES = [
    ("Principle", ["Level and statement", "Why", "What it looks like", "What goes wrong without it", "Hard cases", "How to verify"]),
    ("Pattern", ["Context", "Forces", "Solution", "Principles applied", "Consequences", "Example"]),
    ("Case study", ["The situation", "What makes it difficult", "The chain step by step", "Design decisions", "When something goes wrong", "Governance applied"]),
    ("Reference implementation", ["Role", "Concepts", "What the mechanism does", "Rules", "Concrete form"]),
    ("Field note", ["Context", "What was tried", "What happened", "Principles involved", "What the model should learn"]),
]
for i, (name, rows) in enumerate(TEMPLATES):
    sheet(d, f"t{i}", 20 + i * 194, 60, 182, name, rows, 38)
d.write()

d = new("style-names", "A name reads from the role to the action", 900, 270, P, "Naming in examples")
ROUTE = [("cnx", "role"), ("erp", "system"), ("customer", "object"), ("read", "action")]
TOPIC = [("erp", "system or domain"), ("item", "object"), ("changed", "event")]
d.box("lr", "<b>Route</b>", 20, 66, 90, 50, "note")
for i, (part, meaning) in enumerate(ROUTE):
    d.box(f"r{i}", L(part, meaning), 130 + i * 190, 60, 170, 60, "accent" if i == 0 else "box")
d.box("lt", "<b>Topic</b>", 20, 176, 90, 50, "note")
for i, (part, meaning) in enumerate(TOPIC):
    d.box(f"p{i}", L(part, meaning), 130 + i * 190, 170, 170, 60, "soft")
d.write()

chain("style-metadata", "The front matter of a page is what search engines, previews and agents show", [
    (L("Front matter", "title, description, image"), "accent"),
    (L("Search engines", "title and description"), "box"),
    (L("Link previews", "title, description, image"), "box"),
    (L("/llms.txt", "the index for AI agents"), "soft"),
], P, "Page metadata")

d = new("style-palette", "The legend of every diagram of the site", 900, 330, P, "Diagrams")
LEGEND = [("accent", "Subject", "what the diagram is about"), ("box", "Component", "a part of the estate"),
          ("topic", "Kafka topic", "where two components meet by events"), ("soft", "Asynchronous", "an event, a record"),
          ("ext", "External", "outside the scope")]
for i, (kind, name, meaning) in enumerate(LEGEND):
    d.box(f"l{i}", L(name, meaning), 20 + i * 174, 60, 162, 74, kind)
ARROWS = [("Synchronous call", "calls", {}), ("Event", "publishes", dict(color=BLUE, dashed=True)), ("Forbidden", "never", dict(color=RED, dashed=True))]
for i, (name, label, style) in enumerate(ARROWS):
    y = 164 + i * 54
    d.box(f"a{i}", "", 20, y, 60, 36)
    d.box(f"b{i}", "", 300, y, 60, 36)
    d.edge(f"a{i}", f"b{i}", label, **style)
    d.box(f"n{i}", f"<b>{name}</b>", 380, y + 3, 300, 30, "text")
d.write()

if os.environ.get("RMIA_MANIFEST"):
    with open(os.environ["RMIA_MANIFEST"], "w", encoding="utf-8") as out:
        json.dump(MANIFEST, out, indent=1)
