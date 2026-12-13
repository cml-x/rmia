"""Diagrams 510 to 539: naming by ecosystem, REST and HTTP APIs, EDI and B2B, files and batches."""
import drawing
from drawing import BLUE, INK, RED, Diagram

drawing.KIND["no"] = drawing.FONT + f"fillColor=#ffffff;strokeColor={RED};fontColor={INK};dashed=1;"
drawing.KIND["cap"] = drawing.FONT + f"fillColor=none;strokeColor=none;fontColor={INK};align=center;verticalAlign=top;"
drawing.KIND["left"] = drawing.FONT + f"fillColor=#ffffff;strokeColor={INK};fontColor={INK};align=left;spacingLeft=12;"


def chain(d, ids, label=""):
    for a, b in zip(ids, ids[1:]):
        d.edge(a, b, label)


def row(d, prefix, items, x, y, w, h, gap, link=True):
    """Boxes laid out left to right; items are (label, kind). Returns their ids."""
    ids = []
    for i, (label, kind) in enumerate(items):
        k = f"{prefix}{i}"
        d.box(k, label, x + i * (w + gap), y, w, h, kind)
        ids.append(k)
    if link:
        chain(d, ids)
    return ids


def grid(d, prefix, rows, x, y, widths, h, kinds=None):
    """A table drawn as boxes: the first row is the header."""
    for r, cells in enumerate(rows):
        cx = x
        for c, label in enumerate(cells):
            kind = "soft" if r == 0 else (kinds[r - 1][c] if kinds else "box")
            d.box(f"{prefix}{r}-{c}", label, cx, y + r * h, widths[c], h, kind)
            cx += widths[c]


# --- REST and HTTP APIs ---------------------------------------------------------------------------

# 510: the channel names the audience
d = Diagram("510-rest-entries-by-audience", "The channel names the audience; the marker names the ecosystem", 1000, 430)
for i, (who, entry) in enumerate([("Web shop", "web-api"), ("Mobile app", "mobile-api"), ("Partners over HTTP", "b2b-api"), ("Partners sending files", "edi-gateway")]):
    y = 70 + i * 80
    d.box(f"w{i}", f"<b>{who}</b>", 40, y, 220, 56, "ext")
    d.box(f"e{i}", f"<b>{entry}</b>", 340, y, 220, 56, "accent")
    d.edge(f"w{i}", f"e{i}", "files" if i == 3 else "HTTP")
d.box("no", "never <b>rest-api</b><br>four audiences, four contracts,<br>one transport", 640, 150, 320, 110, "no")
d.write()

# 511: a path, read segment by segment
d = Diagram("511-rest-path-anatomy", "A path reads as domain, major version, resource, identifier and process verb", 1000, 330)
segs = row(d, "p", [("/sales", "accent"), ("/v1", "box"), ("/orders", "box"), ("/{id}", "box"), (":cancel", "soft")], 40, 80, 170, 60, 16, link=False)
for k, label in zip(segs, ["domain", "major version", "resource,<br>plural noun", "one order", "process verb"]):
    x = d.at[k][0]
    d.box(k + "c", label, x, 160, 170, 60, "cap")
d.box("note", "product <b>sales-orders</b> v1 · operationId <b>order.cancel</b>", 40, 250, 920, 40, "cap")
d.write()

# 512: one operation id, one route per component
d = Diagram("512-rest-operation-routes", "One operation id, and the route that serves it in each component", 1000, 400)
ids = row(d, "r", [("<b>sales-orders</b> v1<br>order.create", "box"), ("<b>b2b-api</b><br>api.b2b.order.receive", "accent"),
                   ("<b>sales-flow</b><br>flow.sales.order.create", "box"), ("<b>cnx-orion-sales</b><br>cnx.orion.order.create", "soft")],
          30, 90, 220, 80, 22)
d.box("log", "one correlation identifier, <b>order</b> in every route, each line signed by its component", 30, 230, 940, 50, "cap")
d.box("verb", "the entry <b>receives</b>; the flow decides to <b>create</b>", 30, 300, 940, 40, "cap")
d.write()

# 513: the connector's contract over HTTP
d = Diagram("513-rest-connector-contract", "A flow calls the connector by its component name; each path is one operation", 1000, 420)
d.box("flow", "<b>sales-flow</b>", 20, 107, 150, 60)
d.box("cnx", "<b>cnx-orion-sales</b> · internal contract", 300, 70, 400, 240, "layer")
for i, (path, op) in enumerate([("GET /v1/customers/{id}", "customer.read"), ("POST /v1/orders", "order.create"), ("GET /v1/prices/{item}", "price.read")]):
    d.box(f"op{i}", f"{path}<br>= <b>{op}</b>", 20, 40 + i * 64, 360, 54, "soft", parent="cnx")
d.box("erp", "<b>Orion</b><br>its own functions", 780, 160, 180, 60, "ext")
d.edge("flow", "op0", "mesh", straight=True)
d.edge("cnx", "erp")
d.box("no", "never on the external gateway", 300, 340, 400, 40, "no")
d.write()

# 514: callers named after who calls
d = Diagram("514-rest-consumers", "Callers registered on the gateway are named after the partner or the component that calls", 1000, 380)
d.box("gw", "<b>API gateway</b><br>product sales-orders v1", 380, 150, 240, 80)
d.box("c1", "application <b>distributor</b><br>partner code", 40, 70, 260, 60, "box")
d.box("c2", "application <b>mobile-api</b><br>component name", 40, 250, 260, 60, "box")
d.box("bad", "<b>key-prod-3</b><br>owner unknown", 700, 270, 260, 60, "no")
d.box("cat", "<b>Catalog</b><br>code or name → owner", 700, 160, 260, 60, "soft")
d.edge("c1", "gw")
d.edge("c2", "gw")
d.edge("gw", "cat", "audit", straight=True)
d.write()

# 515: one product on every regional gateway
d = Diagram("515-rest-regional-gateways", "One product on every regional gateway; a qualifier only when the contract differs", 1000, 440)
for i, region in enumerate(["EMEA", "APAC", "Americas"]):
    d.box(f"g{i}", f"<b>{region} gateway</b><br>sales-orders v1<br>/sales/v1/orders", 40 + i * 320, 70, 280, 100, "box")
d.box("same", "same product, same paths; the region is the host and the configuration", 40, 190, 920, 40, "cap")
d.box("fr", "<b>French subsidiary with its own process</b><br>sales-fr-orders v1 · /sales-fr/v1/orders", 40, 260, 600, 70, "accent")
d.box("co", "<b>One global ERP</b><br>companyCode in the order", 680, 260, 280, 70, "soft")
d.box("why", "the qualifier follows the process, never the place", 40, 350, 920, 40, "cap")
d.write()

# --- EDI and B2B ----------------------------------------------------------------------------------

# 516: standard names on the partner side, estate names past the entry
d = Diagram("516-edi-overview", "Standard EDI names stay on the partner side; the estate names what crosses the entry", 1120, 470)
d.box("side", "Partner side · standard names", 20, 60, 400, 380, "layer")
d.box("p", "<b>Partner distributor</b><br>GLN, AS2 id, UNB references", 20, 50, 360, 70, "ext", parent="side")
d.box("f", "/distributor/in/ORDERS/<br>ORDERS · 850", 20, 150, 360, 60, "box", parent="side")
d.box("o", "/distributor/out/ORDRSP/<br>ORDRSP · 855", 20, 290, 360, 60, "box", parent="side")
d.box("e", "<b>edi-gateway</b><br>profile distributor", 470, 160, 200, 60, "accent")
d.box("k", "Kafka cluster", 710, 140, 220, 100, "broker")
d.box("t", "topic <b>edi.orders.received</b>", 10, 44, 200, 46, "topic", parent="k")
d.box("fl", "<b>edi-sales-flow</b>", 960, 160, 140, 60)
d.box("c", "<b>cnx-distributor</b><br>order-response.send", 470, 320, 260, 60, "soft")
d.edge("p", "f")
d.edge("f", "e")
d.edge("e", "t", "", color=BLUE)
d.edge("t", "fl", "", color=BLUE, dashed=True)
d.edge("fl", "c", "", via=[(1030, 220), (1030, 350), (730, 350)])
d.edge("c", "o")
d.write()

# 517: one partner code, identifiers as attributes
d = Diagram("517-edi-partner-codes", "One partner code, and the identifiers the standards require kept as its attributes", 1000, 400)
d.box("code", "partner code<br><b>distributor</b>", 60, 150, 240, 80, "accent")
for i, attr in enumerate(["GLN 5412345000013", "DUNS number", "AS2 identifier", "EDI interchange id + qualifier"]):
    d.box(f"a{i}", attr, 560, 60 + i * 72, 380, 56, "box")
    d.edge("code", f"a{i}", via=[(300, 190), (430, 190), (430, 88 + i * 72), (560, 88 + i * 72)])
d.box("used", "used in profiles, folders, file names, connectors, dashboards", 40, 340, 920, 40, "cap")
d.write()

# 518: a profile on the way in, a connector or a network on the way out
d = Diagram("518-edi-profiles-and-connectors", "Inbound, a partner is a profile of the entry; outbound, a connector or a network", 1000, 450)
d.box("entry", "<b>edi-gateway</b>", 40, 60, 440, 280, "layer")
for i, prof in enumerate(["profile <b>distributor</b>", "profile <b>carrier-north</b>", "… 300 profiles, one mapping per message type"]):
    d.box(f"pr{i}", prof, 20, 40 + i * 74, 400, 56, "soft", parent="entry")
d.box("c1", "<b>cnx-distributor</b><br>one partner's API or server", 560, 80, 400, 70, "box")
d.box("c2", "<b>cnx-b2b-network</b><br>many partners through a provider", 560, 210, 400, 70, "box")
d.box("no", "never <b>edi-distributor-gateway</b>", 40, 370, 440, 46, "no")
d.box("out", "on the way out, the partner is a system that receives", 520, 370, 440, 46, "cap")
d.write()

# 519: standard message types map to one name of the estate
d = Diagram("519-edi-message-types", "EDIFACT and X12 names map to one event or one operation of the estate", 1000, 450)
grid(d, "m", [
    ["<b>EDIFACT</b>", "<b>X12</b>", "<b>Name in the estate</b>"],
    ["ORDERS", "850", "event <b>edi.orders.received</b>"],
    ["ORDRSP", "855", "operation <b>order-response.send</b>"],
    ["DESADV", "856", "<b>despatch-advice.send</b> or edi.despatch-advices.received"],
    ["INVOIC", "810", "<b>invoice.send</b> or edi.invoices.received"],
], 40, 60, [180, 180, 560], 64, kinds=[["box", "box", "accent"], ["box", "box", "box"], ["box", "box", "box"], ["box", "box", "box"]])
d.box("n", "two standards for one document lead to one event", 40, 396, 920, 36, "cap")
d.write()

# 520: folders and file names
d = Diagram("520-edi-folders-and-files", "A partner's tree of folders, and the parts of a file name written by the estate", 1000, 430)
d.box("tree", "/distributor/<br>&nbsp;&nbsp;in/ORDERS/<br>&nbsp;&nbsp;out/ORDRSP/<br>&nbsp;&nbsp;out/INVOIC/", 40, 70, 280, 140, "left")
x = 350
for i, (label, kind, w, cap) in enumerate([("distributor", "accent", 120, "partner"), ("ORDRSP", "box", 110, "message type"),
                                           ("20261204T0815Z", "box", 160, "UTC timestamp"), ("000418", "box", 100, "interchange ref"), (".edi", "box", 90, "extension")]):
    d.box(f"f{i}", label, x, 70, w, 56, kind)
    d.box(f"f{i}c", cap, x, 134, w, 50, "cap")
    x += w + 8
d.box("in", "received files keep the sender's name; the fingerprint identifies them", 40, 250, 920, 40, "cap")
d.box("no", "never a GLN as a folder, as in /5412345000013/in/", 40, 320, 520, 46, "no")
d.write()

# 521: regional hubs and national e-invoicing
d = Diagram("521-edi-regional-einvoicing", "Regional hubs keep the names; a national e-invoicing scheme gets its own flow and connector", 1000, 470)
for i, hub in enumerate(["EMEA hub", "Americas hub"]):
    d.box(f"h{i}", f"<b>{hub}</b><br>edi-gateway", 40 + i * 300, 70, 260, 70, "box")
d.box("p", "partner <b>distributor</b><br>one code, both hubs", 660, 70, 300, 70, "soft")
d.box("it", "<b>billing-einvoicing-it-flow</b>", 40, 220, 400, 60, "accent")
d.box("sdi", "<b>cnx-sdi</b>", 520, 220, 200, 60)
d.box("fr", "<b>billing-einvoicing-fr-flow</b>", 40, 320, 400, 60, "accent")
d.box("pf", "<b>cnx-einvoicing-fr</b>", 520, 320, 200, 60)
d.edge("it", "sdi")
d.edge("fr", "pf")
d.box("why", "own format, own rules,<br>own reasons to change", 760, 250, 200, 100, "cap")
d.write()

# --- Files and batches ----------------------------------------------------------------------------

# 522: overview
d = Diagram("522-files-overview", "A file is stored under a key built by the entry; a run is named after its schedule and period", 1100, 400)
d.box("drop", "/distributor/in/ORDERS/<br>orders-0412.edi", 20, 80, 240, 70, "ext")
d.box("entry", "<b>edi-gateway</b>", 320, 80, 170, 70, "accent")
d.box("bk", "bucket <b>sales-inbound</b><br>distributor/ORDERS/2026/12/04/9f86…a08.edi", 560, 80, 520, 70, "soft")
d.edge("drop", "entry")
d.edge("entry", "bk")
d.box("sch", "schedule <b>billing.close.monthly</b><br>owned by billing-flow", 20, 240, 340, 70, "box")
d.box("job", "<b>billing-flow-close-monthly</b><br>platform resource", 410, 240, 290, 70, "box")
d.box("run", "run <b>billing.close.monthly/2026-11</b>", 760, 240, 320, 70, "accent")
d.edge("sch", "job")
d.edge("job", "run")
d.write()

# 523: buckets by domain and direction
d = Diagram("523-files-buckets", "Storage is named after the domain and the direction; partners and types are segments of the key", 1000, 400)
for i, (b, who) in enumerate([("sales-inbound", "owner: sales"), ("billing-outbound", "owner: billing")]):
    d.box(f"b{i}", f"bucket <b>{b}</b><br>{who}", 40 + i * 480, 70, 440, 70, "accent" if i == 0 else "box")
d.box("k1", "distributor/ORDERS/…", 60, 170, 400, 46, "soft")
d.box("k2", "carrier-north/TRACKING/…", 60, 230, 400, 46, "soft")
d.box("no", "never one bucket per partner,<br>with hundreds of policies nobody reviews", 520, 170, 440, 106, "no")
d.box("n", "partners come and go; domains change rarely", 40, 320, 920, 40, "cap")
d.write()

# 524: keys of received files, names of written files
d = Diagram("524-files-keys-and-names", "A received file is keyed by its fingerprint; a written file is named for the person who receives it", 1040, 420)
d.box("rh", "<b>Received</b>, key built by the entry", 40, 60, 960, 40, "text")
parts = row(d, "k", [("distributor", "accent"), ("ORDERS", "box"), ("2026/12/04", "box"), ("9f86…a08.edi", "soft")], 40, 110, 230, 56, 13, link=False)
d.box("rs", "sender · type · date · fingerprint, so a duplicate lands on the same key", 40, 176, 960, 36, "cap")
d.box("wh", "<b>Written</b>, name read by a person", 40, 230, 960, 40, "text")
parts = row(d, "w", [("billing", "accent"), ("invoices", "box"), ("20261201T0420Z", "box"), ("000012.csv", "soft")], 40, 280, 230, 56, 13, link=False)
d.box("ws", "sender · type · UTC time · sequence, which sorts in time and shows a gap", 40, 346, 960, 36, "cap")
d.write()

# 525: manifests, markers, checksums
d = Diagram("525-files-manifests", "A manifest, a marker and a checksum each add a fixed suffix to the name of their file", 1000, 400)
d.box("f", "<b>billing_invoices_20261201T0420Z_000012.csv</b>", 40, 70, 920, 56, "accent")
for i, (sfx, what) in enumerate([(".manifest.json", "fingerprint, records, period, chain identifier"), (".done", "completion marker, when agreed"), (".sha256", "checksum published alone")]):
    d.box(f"s{i}", f"<b>{sfx}</b><br>{what}", 40 + i * 310, 170, 290, 90, "soft")
    d.edge("f", f"s{i}", via=[(185 + i * 310, 126), (185 + i * 310, 170)])
d.box("no", "never .ok or .complete beside .done", 40, 300, 600, 46, "no")
d.write()

# 526: schedules and runs
d = Diagram("526-files-schedules-and-runs", "A schedule is named after the business rhythm; each run after the period it covers", 1040, 440)
d.box("sch", "schedule <b>billing.close.monthly</b><br>1st of the month, 2 a.m., head office time zone", 40, 60, 560, 70, "accent")
d.box("own", "owned by <b>billing-flow</b> (D1)", 660, 60, 340, 70, "box")
d.box("a1", "attempt at 02:00<br>stopped at 03:10", 40, 190, 300, 70, "box")
d.box("a2", "attempt at 03:10<br>resumes", 40, 290, 300, 70, "box")
d.box("run", "run <b>billing.close.monthly/2026-11</b><br>one identifier for both attempts", 440, 230, 560, 80, "soft")
d.edge("a1", "run", via=[(340, 225), (390, 225), (390, 260), (440, 260)])
d.edge("a2", "run", via=[(340, 325), (390, 325), (390, 285), (440, 285)])
d.box("no", "an identifier from the start time would make two runs", 440, 340, 560, 46, "no")
d.write()

# 527: archives and retention
d = Diagram("527-files-archives", "Archives keep their key under an archive prefix, with a retention rule named after its obligation", 1000, 380)
d.box("live", "billing-outbound/<br><b>invoices/…/000012.csv</b>", 40, 70, 400, 70, "box")
d.box("arc", "billing-outbound/<b>archive/</b><br>invoices/…/000012.csv", 560, 70, 400, 70, "soft")
d.edge("live", "arc", "same key")
d.box("rule", "lifecycle rule <b>invoices-legal-retention</b><br>duration and legal basis in the catalog", 560, 180, 400, 80, "accent")
d.edge("rule", "arc")
d.box("no", "never archive-10y, because the rule changes and the name lies", 40, 200, 400, 46, "no")
d.write()

# 528: regional buckets
d = Diagram("528-files-regional-buckets", "Bucket names take the region because the platform demands it; everything inside stays the same", 1000, 400)
for i, region in enumerate(["eu", "us"]):
    d.box(f"b{i}", f"bucket <b>&lt;org&gt;-sales-inbound-{region}</b>", 40 + i * 480, 70, 440, 260, "layer")
    d.box(f"k{i}", "distributor/ORDERS/2026/12/04/…", 20, 50, 400, 50, "soft", parent=f"b{i}")
    d.box(f"s{i}", "archive/distributor/ORDERS/2026/11/…", 20, 120, 400, 50, "soft", parent=f"b{i}")
    d.box(f"f{i}", "written by <b>edi-gateway</b>, same keys in every region", 20, 190, 400, 50, "box", parent=f"b{i}")
d.box("n", "bucket names are global in the large object stores, so the region suffix is required", 40, 350, 920, 36, "cap")
d.write()
