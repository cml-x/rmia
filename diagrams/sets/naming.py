"""Diagrams 460 to 499: the pages of the naming conventions section."""
import drawing
from drawing import BLUE, INK, RED, Diagram

drawing.KIND["no"] = drawing.FONT + f"fillColor=#ffffff;strokeColor={RED};fontColor={INK};dashed=1;"
drawing.KIND["cap"] = drawing.FONT + f"fillColor=none;strokeColor=none;fontColor={INK};align=center;verticalAlign=top;"


def chain(d, ids):
    for a, b in zip(ids, ids[1:]):
        d.edge(a, b)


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


def vbroker(d, id, x, y, w, topics, th=54, gap=16, label="Kafka cluster"):
    """A Kafka cluster with its topics stacked from top to bottom; returns the centre y of each topic."""
    top = 14 + round(12 * d.scale * 1.3)
    h = top + len(topics) * (th + gap) - gap + 16
    d.box(id, label, x, y, w, h, "broker")
    for i, (tid, name) in enumerate(topics):
        d.box(tid, f"topic <b>{name}</b>", 20, top + i * (th + gap), w - 40, th, "topic", parent=id)
    return [y + top + i * (th + gap) + th // 2 for i in range(len(topics))]


# 460: the grammar of a name
d = Diagram("460-naming-grammar", "A name reads from the role to the action or the event", 960, 490)
grid(d, "g", [
    ["<b>Role marker</b>", "<b>Scope</b>", "<b>Object</b>", "<b>Action or event</b>"],
    ["flow", "sales", "order", "create"],
    ["cnx", "orion", "customer", "read"],
    ["api", "b2b", "order", "receive"],
    ["no marker, as a topic is a fact", "sales", "order", "created"],
], 40, 70, [220, 220, 220, 220], 64,
    kinds=[["accent", "box", "box", "box"], ["accent", "box", "box", "box"], ["accent", "box", "box", "box"], ["ext", "box", "box", "box"]])
d.box("n1", "route <b>flow.sales.order.create</b> · operation <b>cnx.orion.customer.read</b> · route <b>api.b2b.order.receive</b> · topic <b>sales.order.created</b>", 40, 420, 880, 50, "text")
d.write()

# 461: each segment answers a question
d = Diagram("461-naming-segments-questions", "Each segment of a name answers a question asked during an incident", 960, 380)
segs = row(d, "s", [("<b>Role</b><br>cnx", "accent"), ("<b>Scope</b><br>orion", "box"), ("<b>Object</b><br>customer", "box"), ("<b>Action</b><br>read", "box")], 40, 70, 200, 70, 26, link=False)
qs = row(d, "q", [("Which role? Policies check the direction of calls", "soft"), ("Whose? Dashboards group, the catalog gives the owner", "soft"),
                  ("Which data? Lineage follows the object", "soft"), ("What was done? Alerts and audit", "soft")], 40, 220, 200, 110, 26, link=False)
for a, b in zip(segs, qs):
    d.edge(a, b)
d.write()

# 462: vocabularies in the catalog
d = Diagram("462-naming-vocabularies", "Names are assembled from vocabularies owned in the catalog", 1000, 570)
voc = [("<b>Domain codes</b><br>sales, billing, pricing", "box"), ("<b>Application codes</b><br>orion, atlas, from the portfolio", "box"),
       ("<b>Role codes</b><br>erp, wms, crm", "box"), ("<b>Channel codes</b><br>web, b2b, edi", "box"), ("<b>Role markers</b><br>cnx-, -flow, -api, -gateway", "box")]
for i, (label, kind) in enumerate(voc):
    d.box(f"v{i}", label, 40, 70 + i * 96, 250, 76, kind)
d.box("cat", "<b>Catalog</b><br>each list has an owner", 390, 237, 200, 110, "db")
names = ["sales-flow", "cnx-orion-sales", "erp.item.changed", "b2b-api", "sales.order.created"]
for i, n in enumerate(names):
    d.box(f"o{i}", f"<b>{n}</b>", 700, 70 + i * 96, 260, 76, "accent" if i == 0 else "soft")
for i in range(5):
    d.edge(f"v{i}", "cat", via=[(290, 108 + i * 96), (340, 108 + i * 96), (340, 292), (390, 292)], straight=True)
    d.edge("cat", f"o{i}", via=[(590, 292), (645, 292), (645, 108 + i * 96), (700, 108 + i * 96)], straight=True)
d.write()

# 463: N1, the role marker read by a policy
d = Diagram("463-naming-n1-role", "N1 · The role marker lets a policy check calls from names alone", 1000, 400)
ids = row(d, "r", [("<b>web-api</b>", "box"), ("<b>sales-flow</b>", "accent"), ("<b>cnx-orion-sales</b>", "box"), ("<b>Orion</b> · ERP", "db")], 40, 200, 200, 70, 46)
d.box("pol", "<b>Admission policy</b><br>reads the closed list of markers (-api, -gateway, -flow, cnx-) and the allowed directions", 300, 60, 400, 76, "soft")
d.edge("pol", "r1", via=[(430, 136), (430, 200)], straight=True, color=BLUE, dashed=True)
d.edge("pol", "r2", via=[(570, 136), (570, 200)], straight=True, color=BLUE, dashed=True)
d.edge("r2", "r1", "cnx calling a flow is refused", via=[(650, 270), (650, 330), (380, 330), (380, 270)], color=RED, dashed=True)
d.write()

# 464: N2, what stands in the scope segment
d = Diagram("464-naming-n2-scope", "N2 · The scope names a domain, a system or a channel", 960, 440)
d.box("ok", "<b>Allowed in the scope</b>", 40, 70, 400, 44, "soft")
for i, label in enumerate(["Domain · sales-flow", "System · cnx-orion", "Channel · web-api"]):
    d.box(f"a{i}", label, 40, 130 + i * 76, 400, 60, "accent" if i == 0 else "box")
d.box("ko", "<b>Never in the scope</b>", 520, 70, 400, 44, "soft")
for i, label in enumerate(["Team · team-falcon-flow", "Product brand · cnx-sap", "Version or environment · sales-flow-v2-prod", "Project · erp2027-flow"]):
    d.box(f"b{i}", label, 520, 130 + i * 72, 400, 58, "no")
d.write()

# 465: N3, the connector translates names too
d = Diagram("465-naming-n3-published-language", "N3 · The connector translates the vocabulary as well as the format", 1000, 400)
d.box("erp", "<b>Orion</b> · ERP<br>tables, transactions, change pointers", 40, 90, 220, 90, "ext")
d.box("cnx", "<b>cnx-orion</b><br>translates", 420, 100, 160, 70, "accent")
d.broker("k", 660, 70, 300, 130, [("t1", "erp.item.changed")])
d.box("cons", "<b>catalog-flow</b><br>reads the published language only", 660, 270, 300, 70)
d.edge("erp", "cnx", "system words")
d.edge("cnx", "t1", "publishes")
d.edge("t1", "cons", "consumes", color=BLUE, dashed=True)
d.box("cap", "No table name, job name or remote function crosses the connector", 40, 280, 480, 50, "text")
d.write()

# 466: N4, a rename in three steps
d = Diagram("466-naming-n4-rename", "N4 · A rename runs in three steps, like a contract version", 1000, 340)
row(d, "s", [("<b>1 · Declare</b><br>the new name in the catalog, beside the old one", "box"),
             ("<b>2 · Serve both</b><br>alias period with double publication, both accesses", "accent"),
             ("<b>3 · Retire</b><br>the old name, once its use is at zero", "box")], 40, 80, 280, 110, 40)
d.box("ex", "In a topic rename, <b>erp.item.changed</b> is published on old and new topics until every consumer has moved", 40, 240, 920, 50, "text")
d.write()

# 467: N5, the character set every tool accepts
d = Diagram("467-naming-n5-characters", "N5 · Lowercase ASCII, hyphens and dots are what every tool accepts", 1000, 460)
d.box("name", "<b>cnx-orion-sales</b><br>sales.order.created", 380, 180, 240, 90, "accent")
tools = [("DNS label · 63 characters", 40, 70), ("Kubernetes label value", 40, 190), ("Kafka ACL pattern", 40, 310),
         ("Metric label", 720, 70), ("File system path", 720, 190), ("Git directory", 720, 310)]
for i, (label, x, y) in enumerate(tools):
    d.box(f"t{i}", label, x, y, 240, 64)
    if x < 380:
        d.edge("name", f"t{i}", via=[(380, 225), (330, 225), (330, y + 32), (280, y + 32)], straight=True)
    else:
        d.edge("name", f"t{i}", via=[(620, 225), (670, 225), (670, y + 32), (720, y + 32)], straight=True)
d.box("bad", "<b>Cnx_ERP Sales</b> · uppercase, underscore and space, refused by at least one tool", 260, 390, 480, 50, "no")
d.write()

# 468: N6, from the alert to the owner
d = Diagram("468-naming-n6-owner", "N6 · From the name in an alert to the team that answers", 1000, 300)
row(d, "o", [("<b>Alert</b><br>lag on cnx-orion-sales", "box"), ("<b>Catalog</b><br>looked up by name", "db"),
             ("<b>Owner</b><br>ERP team and its on-call rotation", "accent")], 40, 90, 260, 100, 70)
d.box("gap", "A name the catalog does not know is an undeclared component (F4)", 40, 230, 920, 40, "text")
d.write()

# 469: N7, one name everywhere
d = Diagram("469-naming-n7-one-name", "N7 · The same name in every place the component appears", 1000, 480)
d.box("c", "<b>cnx-orion-sales</b>", 380, 200, 240, 70, "accent")
places = [("Repository · connectors/cnx-orion-sales/", 40, 70), ("Deployment · cnx-orion-sales", 40, 200), ("Kafka user · cnx-orion-sales", 40, 330),
          ("Consumer groups · cnx-orion-sales.*", 720, 70), ("Metric and log label", 720, 200), ("Catalog entry", 720, 330)]
for i, (label, x, y) in enumerate(places):
    d.box(f"p{i}", label, x, y, 260, 70)
    if x < 380:
        d.edge("c", f"p{i}", via=[(380, 235), (330, 235), (330, y + 35), (300, y + 35)], straight=True)
    else:
        d.edge("c", f"p{i}", via=[(620, 235), (670, 235), (670, y + 35), (720, y + 35)], straight=True)
d.box("j", "One key joins the declared map and the observed traffic (F4)", 280, 420, 440, 40, "text")
d.write()

# 470: three roles, three patterns
d = Diagram("470-naming-three-roles", "Each role is named after what changes it", 1200, 340)
d.box("em", "<b>Web shop</b>", 40, 110, 160, 70, "ext")
ids = row(d, "r", [("<b>web-api</b>", "box"), ("<b>sales-flow</b>", "accent"), ("<b>cnx-orion-sales</b>", "box")], 260, 110, 210, 70, 60)
d.box("erp", "<b>ERP</b>", 1060, 110, 100, 70, "db")
d.edge("em", "r0")
d.edge("r2", "erp")
for i, cap in enumerate(["named after its channel, marked by its ecosystem", "named after its domain", "named after its system instance and object set"]):
    d.box(f"c{i}", cap, 260 + i * 270, 200, 210, 60, "cap")
d.write()

# 471: entries per channel, partners as profiles
d = Diagram("471-naming-entries", "A new partner is a profile of the entry; a new channel is a new entry", 1000, 470)
for i, p in enumerate(["Distributor", "Second distributor", "Third distributor"]):
    d.box(f"p{i}", f"<b>{p}</b><br>EDI orders", 40, 70 + i * 100, 220, 70, "ext")
d.box("edi", "<b>edi-gateway</b><br>one profile per partner, with identifiers, variants, quota", 360, 150, 300, 110, "accent")
for i in range(3):
    d.edge(f"p{i}", "edi", via=[(260, 105 + i * 100), (310, 105 + i * 100), (310, 205), (360, 205)], straight=True)
d.box("b2b", "<b>B2B platform</b><br>own security model", 40, 380, 220, 70, "ext")
d.box("b2be", "<b>b2b-api</b><br>new channel code b2b", 360, 380, 300, 70)
d.edge("b2b", "b2be")
d.box("no", "<b>edi-distributor2-gateway</b><br>one entry per partner duplicates the mapping (A2)", 720, 150, 240, 110, "no")
d.write()

# 472: flows named after the domain, split by process
d = Diagram("472-naming-flows", "A flow is named after its domain, then split by process when the domain grows", 1000, 380)
d.box("f", "<b>sales-flow</b><br>one process", 40, 120, 220, 80, "accent")
d.box("f1", "<b>sales-orders-flow</b>", 400, 70, 240, 70)
d.box("f2", "<b>sales-returns-flow</b><br>own rules, own owner", 400, 180, 240, 80)
d.edge("f", "f1", via=[(330, 160), (330, 105), (400, 105)], straight=True, dashed=True)
d.edge("f", "f2", via=[(330, 160), (330, 220), (400, 220)], straight=True, dashed=True)
d.box("no", "<b>erp-crm-flow</b><br>named after a cable between two systems", 720, 120, 240, 90, "no")
d.box("cap", "The split is a governed rename (N4). A flow described only by two system names has not found its process yet", 40, 300, 920, 40, "text")
d.write()

# 473: connectors per system instance and object set
d = Diagram("473-naming-connectors", "One connector per coherent set of objects of a system instance", 1000, 440)
cn = [("<b>cnx-orion-sales</b><br>orders, customers, prices", "accent"), ("<b>cnx-orion-finance</b><br>invoices, payments", "box"),
      ("<b>cnx-orion-stock</b><br>stock levels", "box")]
d.box("erp", "<b>Orion</b><br>application code orion<br>role code erp", 480, 160, 180, 96, "db")
for i, (label, kind) in enumerate(cn):
    d.box(f"c{i}", label, 40, 70 + i * 100, 300, 76, kind)
    d.edge(f"c{i}", "erp", via=[(340, 108 + i * 100), (420, 108 + i * 100), (420, 208), (480, 208)], straight=True)
d.box("w", "<b>cnx-atlas</b><br>short form of a single connector", 720, 70, 240, 76)
d.box("wms", "<b>Atlas</b> · WMS", 760, 210, 160, 80, "db")
d.edge("w", "wms")
d.box("cap", "Connectors carry the application code (orion, atlas), topics the role code (erp, wms), never the product", 40, 380, 920, 40, "text")
d.write()

# 474: route names
d = Diagram("474-naming-routes", "A route name repeats its component, then names the object and the verb", 1060, 300)
row(d, "r", [("<b>web-api</b><br>api.web.order.receive", "box"), ("<b>sales-flow</b><br>flow.sales.order.create", "accent"),
             ("<b>cnx-orion-sales</b><br>cnx.orion.customer.read", "box")], 40, 90, 300, 90, 50)
d.box("cap", "Verbs come from a short list kept with the published language: read, create, update, cancel, then the domain's own", 40, 220, 980, 50, "text")
d.write()

# 475: names that point to a problem
d = Diagram("475-naming-smells", "Six names that point to a design problem", 960, 520)
bad = ["erp-crm-sync", "cnx-sap", "edi-distributor2-gateway", "sales-flow-v2", "order-service", "cnx-orion-team-blue"]
good = ["customer-flow, or cnx-orion and cnx-crm", "cnx-orion", "edi-gateway with a partner profile", "sales-flow, versioned contracts", "sales-flow or cnx-orion-sales", "cnx-orion-sales"]
d.box("h1", "<b>Name seen</b>", 40, 60, 400, 44, "soft")
d.box("h2", "<b>Corrected</b>", 520, 60, 400, 44, "soft")
for i, (b, g) in enumerate(zip(bad, good)):
    d.box(f"b{i}", b, 40, 120 + i * 66, 400, 52, "no")
    d.box(f"g{i}", g, 520, 120 + i * 66, 400, 52)
    d.edge(f"b{i}", f"g{i}")
d.write()

# 476: anatomy of a topic name
d = Diagram("476-naming-topic-anatomy", "An event topic names its source, its object and an event in the past tense", 960, 360)
row(d, "s", [("<b>erp</b><br>the source, a system's role code or a domain", "accent"), ("<b>item</b><br>object of the published language", "box"),
             ("<b>changed</b><br>event, past participle", "box")], 40, 80, 280, 90, 20, link=False)
d.broker("k", 40, 220, 880, 110, [("t1", "erp.item.changed"), ("t2", "sales.order.created"), ("t3", "billing.invoice.issued")])
d.write()

# 477: the source segment follows the owner of the fact
d = Diagram("477-naming-topic-source", "The source is the system for a system fact, the domain for a business fact", 1000, 340)
ys = vbroker(d, "k", 440, 70, 500, [("t1", "erp.item.changed"), ("t2", "sales.order.created")], th=64, gap=40)
d.box("cnx", "<b>cnx-orion</b><br>publishes a fact of the ERP", 40, ys[0] - 40, 260, 80)
d.box("flow", "<b>sales-flow</b><br>publishes a fact it owns", 40, ys[1] - 40, 260, 80, "accent")
d.edge("cnx", "t1", "source = system")
d.edge("flow", "t2", "source = domain")
d.write()

# 478: command topics
d = Diagram("478-naming-command-topics", "A command topic and its two outcome topics share the system and the operation", 1100, 400)
ys = vbroker(d, "k", 340, 60, 420, [("req", "erp.extraction.requested"), ("ok", "erp.extraction.ready"), ("ko", "erp.extraction.failed")])
d.box("flow", "<b>billing-flow</b>", 40, ys[0] - 30, 200, 60, "accent")
d.box("cnx", "<b>cnx-orion</b>", 860, ys[0] - 30, 200, 60)
d.edge("flow", "req", "command")
d.edge("req", "cnx", "consumes", color=BLUE, dashed=True)
d.edge("cnx", "ok", "outcome", via=[(960, ys[0] + 30), (960, ys[1]), (760, ys[1])], straight=True)
d.edge("ok", "flow", "consumes", via=[(340, ys[1]), (140, ys[1]), (140, ys[0] + 30)], straight=True, color=BLUE, dashed=True)
d.edge("cnx", "ko", via=[(1010, ys[0] + 30), (1010, ys[2]), (760, ys[2])], straight=True)
d.write()

# 479: versions and error topics
d = Diagram("479-naming-versions-dlq", "A breaking change opens a .v2 topic; a failed event lands in the consumer's domain", 1100, 400)
ys = vbroker(d, "k", 340, 60, 420, [("v1", "erp.item.changed"), ("v2", "erp.item.changed.v2"), ("dlq", "catalog.dlq")])
d.box("cnx", "<b>cnx-orion</b><br>double publication", 40, ys[0] - 10, 200, 80)
d.box("cons", "<b>catalog-flow</b>", 860, ys[1] - 30, 200, 60, "accent")
d.edge("cnx", "v1", via=[(240, ys[0]), (340, ys[0])], straight=True)
d.edge("cnx", "v2", via=[(290, ys[0] + 50), (290, ys[1]), (340, ys[1])], straight=True)
d.edge("v2", "cons", "consumes", color=BLUE, dashed=True)
d.edge("cons", "dlq", "after its retries", via=[(960, ys[1] + 30), (960, ys[2]), (760, ys[2])], straight=True, color=RED, dashed=True)
d.write()

# 480: consumer groups
d = Diagram("480-naming-consumer-groups", "Consumer groups are named after the component that consumes", 1100, 340)
ys = vbroker(d, "k", 40, 60, 400, [("t1", "erp.item.changed"), ("t2", "sales.order.created")], th=64, gap=50)
d.box("g1", "group <b>catalog-flow.items</b>", 520, ys[0] - 32, 300, 64, "soft")
d.box("g2", "group <b>logistics-flow.orders</b>", 520, ys[1] - 32, 300, 64, "soft")
d.box("c1", "<b>catalog-flow</b>", 880, ys[0] - 32, 180, 64, "accent")
d.box("c2", "<b>logistics-flow</b>", 880, ys[1] - 32, 180, 64)
d.edge("t1", "g1", color=BLUE, dashed=True)
d.edge("t2", "g2", color=BLUE, dashed=True)
d.edge("g1", "c1")
d.edge("g2", "c2")
d.write()

# 481: schema subjects
d = Diagram("481-naming-schema-subjects", "The subject of a schema is derived from the name of its topic", 1000, 340)
d.broker("k", 40, 80, 380, 120, [("t1", "sales.order.created")])
d.box("reg", "<b>Schema registry</b>", 520, 60, 400, 50, "soft")
d.box("s1", "subject <b>sales.order.created-key</b>", 520, 130, 400, 54)
d.box("s2", "subject <b>sales.order.created-value</b><br>record sales.OrderCreated", 520, 200, 400, 70, "accent")
d.edge("t1", "s1", via=[(420, 157), (520, 157)], straight=True)
d.edge("t1", "s2", via=[(470, 157), (470, 235), (520, 235)], straight=True)
d.write()

# 482: environments belong to the cluster
d = Diagram("482-naming-topic-environment", "The environment belongs to the cluster, never to the topic name", 1000, 400)
d.broker("acc", 40, 70, 420, 120, [("a1", "sales.order.created")], label="Kafka cluster · acceptance")
d.broker("prd", 540, 70, 420, 120, [("p1", "sales.order.created")], label="Kafka cluster · production")
d.box("f", "<b>sales-flow</b><br>same name and configuration keys in both", 300, 250, 400, 70, "accent")
d.edge("f", "a1", via=[(400, 250), (250, 250), (250, 190)], straight=True)
d.edge("f", "p1", via=[(600, 250), (750, 250), (750, 190)], straight=True)
d.box("no", "<b>sales.order.created.prod</b>", 40, 330, 300, 50, "no")
d.write()

# 483: the chain code over the components
d = Diagram("483-naming-chain-code", "A chain code designates the whole chain; component names designate its pieces", 1100, 440)
d.box("code", "<b>SAL-012</b> · web order capture · owned by the sales domain", 40, 60, 1020, 50, "soft")
ids = row(d, "c", [("<b>web-api</b>", "box"), ("<b>sales-flow</b>", "accent"), ("<b>cnx-orion-sales</b>", "box")], 40, 160, 200, 70, 60)
d.box("erp", "<b>ERP</b>", 820, 160, 120, 70, "db")
d.edge("c2", "erp")
ys = vbroker(d, "k", 420, 300, 360, [("t1", "sales.order.created")])
d.box("log", "<b>logistics-flow</b>", 860, ys[0] - 30, 200, 60)
d.edge("c1", "t1", "publishes", via=[(390, 230), (390, ys[0]), (440, ys[0])])
d.edge("t1", "log", color=BLUE, dashed=True)
d.write()

# 484: ownership of a chain
d = Diagram("484-naming-code-ownership", "The code belongs to the domain whose decision the chain carries", 1000, 340)
d.box("a", "<b>SAL-012</b> · web order capture", 40, 70, 420, 60, "accent")
d.box("a1", "Owned by <b>sales</b>, although logistics consumes its event", 40, 150, 420, 70)
d.box("b", "<b>BIL-003</b> · monthly billing close", 540, 70, 420, 60, "accent")
d.box("b1", "Owned by <b>billing</b>, although it runs against the ERP", 540, 150, 420, 70)
d.edge("a", "a1")
d.edge("b", "b1")
d.box("cap", "Prefix from the domain vocabulary, number in sequence, never reused", 40, 260, 920, 40, "text")
d.write()

# 485: identifier per execution, code per design
d = Diagram("485-naming-identifier-vs-code", "The chain identifier follows one execution; the chain code names the design", 1000, 380)
d.box("code", "<b>Chain code SAL-012</b> · the same for every execution", 40, 60, 920, 50, "soft")
for i, o in enumerate(["first order", "second order", "third order"]):
    d.box(f"e{i}", f"<b>Execution</b> · {o}<br>its own chain identifier", 40 + i * 320, 170, 280, 80, "accent" if i == 0 else "box")
    d.edge("code", f"e{i}", via=[(180 + i * 320, 110), (180 + i * 320, 170)], straight=True)
d.box("cap", "A trace carries both, the identifier to follow one order and the code to know the chain", 40, 300, 920, 40, "text")
d.write()

# 486: the code survives the components
d = Diagram("486-naming-code-survives", "The chain keeps its code when its connectors are replaced", 1000, 380)
d.box("code", "<b>SAL-012</b> · same catalog entry, same history of incidents", 40, 60, 920, 50, "soft")
d.box("old", "<b>Before</b><br>sales-flow → cnx-orion → former ERP", 40, 170, 400, 80)
d.box("new", "<b>After</b><br>sales-flow → cnx-orion-sales → new ERP", 560, 170, 400, 80, "accent")
d.edge("old", "new", "replacement")
d.box("cap", "Error rates before and after are compared with one query on the code", 40, 300, 920, 40, "text")
d.write()

# 487: legacy codes mapped to chains
d = Diagram("487-naming-legacy-mapping", "Several legacy point-to-point interfaces map to one chain", 1000, 420)
leg = [("<b>IF-0042</b><br>web shop to ERP, orders", 70), ("<b>IF-0043</b><br>ERP to WMS, orders to prepare", 170), ("<b>IF-0107</b><br>ERP to web shop, stock levels", 290)]
for i, (label, y) in enumerate(leg):
    d.box(f"l{i}", label, 40, y, 320, 76, "ext")
d.box("s12", "<b>SAL-012</b> · web order capture", 600, 110, 340, 70, "accent")
d.box("s15", "<b>SAL-015</b> · stock publication", 600, 290, 340, 76)
d.edge("l0", "s12", via=[(360, 108), (480, 108), (480, 145), (600, 145)], straight=True)
d.edge("l1", "s12", via=[(360, 208), (480, 208), (480, 145), (600, 145)], straight=True)
d.edge("l2", "s15")
d.box("cap", "Illustrative codes. Legacy codes stay searchable in the catalog", 40, 380, 920, 30, "text")
d.write()

# 488: the name path
d = Diagram("488-naming-name-path", "The component name passes unchanged from the repository to the running deployment", 1100, 300)
row(d, "p", [("<b>Repository</b><br>connectors/cnx-orion-sales/", "box"), ("<b>Pipeline</b><br>cnx-orion-sales", "box"),
             ("<b>Deployment</b><br>cnx-orion-sales", "accent"), ("<b>Kafka user</b><br>cnx-orion-sales", "box")], 40, 90, 230, 90, 40)
d.box("cap", "The environment is added by the platform around the name, never inside it", 40, 220, 1020, 40, "text")
d.write()

# 489: projects deliver components, they do not name them
d = Diagram("489-naming-repositories", "A delivery project produces components; it does not name them", 1000, 440)
d.box("proj", "<b>Project · new web shop</b><br>ends at delivery", 40, 160, 240, 90, "ext")
comps = ["web-api", "sales-flow", "cnx-orion-sales"]
for i, c in enumerate(comps):
    d.box(f"c{i}", f"<b>{c}</b><br>repository or directory of the same name", 400, 70 + i * 110, 300, 80, "accent" if i == 1 else "box")
    d.edge("proj", f"c{i}", via=[(280, 205), (340, 205), (340, 110 + i * 110), (400, 110 + i * 110)], straight=True, dashed=True)
d.box("hist", "<b>Catalog history</b><br>and change requests keep the project code", 760, 160, 200, 90, "db")
d.edge("proj", "hist", "project code kept here", via=[(160, 250), (160, 400), (860, 400), (860, 250)], color=BLUE, dashed=True)
d.write()

# 490: namespaces
d = Diagram("490-naming-namespaces", "Namespaces follow the domain, the layer and the locks around each system", 1100, 420)
d.box("gw", "<b>Internet gateway</b>", 40, 60, 200, 60, "ext")
d.box("ns1", "web-entries", 40, 160, 240, 130, "layer")
d.box("e", "<b>web-api</b>", 20, 50, 200, 56, "box", "ns1")
d.box("ns2", "sales-flows", 320, 160, 260, 200, "layer")
d.box("f1", "<b>sales-flow</b>", 30, 50, 200, 56, "accent", "ns2")
d.box("f2", "<b>sales-returns-flow</b>", 30, 124, 200, 56, "box", "ns2")
d.box("ns3", "system-orion", 620, 120, 260, 260, "layer")
for i, c in enumerate(["cnx-orion-sales", "cnx-orion-finance", "cnx-orion-stock"]):
    d.box(f"c{i}", f"<b>{c}</b>", 30, 50 + i * 68, 200, 54, "box", "ns3")
d.box("erp", "<b>Orion</b><br>visible from system-orion only", 920, 200, 140, 100, "db")
d.edge("gw", "e", via=[(140, 120), (140, 210)], straight=True)
d.edge("e", "f1")
d.edge("f1", "c0")
d.edge("c1", "erp", via=[(850, 265), (920, 265)], straight=True)
d.write()

# 491: labels checked at admission
d = Diagram("491-naming-labels", "Five labels on every resource, checked at admission against the vocabularies", 1000, 400)
d.box("dep", "<b>Deployment cnx-orion-sales</b><br>domain: sales<br>layer: connector<br>system: erp<br>owner: ERP team<br>chain-id, criticality", 40, 70, 320, 220, "accent")
d.box("pol", "<b>Admission policy</b><br>labels present, values known", 440, 130, 240, 100, "soft")
d.box("cat", "<b>Catalog</b><br>vocabularies", 760, 120, 200, 120, "db")
d.edge("dep", "pol")
d.edge("cat", "pol", "reads", via=[(760, 180), (680, 180)], straight=True)
d.box("no", "A missing label or unknown code is refused, with the rule it breaks", 440, 300, 520, 50, "no")
d.edge("pol", "no", via=[(560, 230), (560, 300)], straight=True, color=RED, dashed=True)
d.write()

# 492: environments
d = Diagram("492-naming-environments", "The same names in every environment; only the clusters differ", 1000, 400)
for i, (env, x) in enumerate([("integration-acc", 40), ("integration-prod", 520)]):
    d.box(f"cl{i}", env, x, 70, 440, 220, "layer")
    d.box(f"f{i}", "<b>sales-flow</b>", 20, 60, 190, 60, "accent", f"cl{i}")
    d.box(f"c{i}", "<b>cnx-orion-sales</b>", 230, 60, 190, 60, "box", f"cl{i}")
    d.box(f"cfg{i}", "configuration and secrets of the environment", 20, 140, 400, 56, "soft", f"cl{i}")
    d.edge(f"f{i}", f"c{i}")
d.box("no", "<b>sales-flow-prod</b> · a name per environment breaks N7", 260, 320, 480, 50, "no")
d.write()

# 493: fixed by the model, set by the organization
d = Diagram("493-naming-fixed-and-local", "The model fixes the grammar of names; the organization fills in the vocabularies", 1000, 440)
d.box("fix", "<b>Fixed by the model</b><br>a visible role, from a closed list of markers<br>two codes per system, instance and role<br>segment order · separators<br>no environment, team, product, version or project<br>topic suffixes .requested .ready .failed .v2 .dlq", 40, 70, 440, 200, "accent")
d.box("loc", "<b>Set by the organization</b><br>marker words: -api, -gateway, -mcp, -entry<br>application, role, domain, channel, partner codes<br>code lengths · entity qualifier<br>chain code format · repository layout", 520, 70, 440, 200, "soft")
d.box("name", "<b>cnx-vega-sales</b>", 340, 340, 320, 60)
d.edge("fix", "name", via=[(260, 270), (260, 370), (340, 370)], straight=True)
d.edge("loc", "name", via=[(740, 270), (740, 370), (660, 370)], straight=True)
d.write()

# 494: entities and countries
d = Diagram("494-naming-entities", "The entity qualifier goes on the system instance or the local process, nowhere else", 1100, 440)
d.box("e1", "<b>Vega</b> · ERP France", 40, 70, 220, 70, "db")
d.box("e2", "<b>Helios</b> · ERP Germany", 40, 200, 220, 70, "db")
d.box("c1", "<b>cnx-vega-sales</b>", 330, 70, 260, 70)
d.box("c2", "<b>cnx-helios-sales</b>", 330, 200, 260, 70)
d.edge("c1", "e1")
d.edge("c2", "e2")
d.box("lf", "<b>sales-fr-flow</b><br>a local process of the French entity", 660, 70, 380, 70)
d.box("sh", "<b>catalog-flow</b><br>shared, so the entity is a field, entity: FR", 660, 200, 380, 70, "accent")
d.box("no", "<b>cnx-fr-wms</b> · qualifier on the only WMS of the group", 330, 340, 500, 50, "no")
d.write()

# 495: mergers
d = Diagram("495-naming-merger", "Two ERP instances, two application codes, one published language", 1180, 420)
d.box("e1", "<b>Orion</b><br>group ERP", 40, 70, 200, 76, "db")
d.box("e2", "<b>Kepler</b><br>acquired company's ERP", 40, 220, 200, 76, "db")
d.box("c1", "<b>cnx-orion-sales</b>", 320, 80, 240, 60)
d.box("c2", "<b>cnx-kepler-sales</b>", 320, 230, 240, 60)
d.edge("c1", "e1")
d.edge("c2", "e2")
d.box("f", "<b>sales-flow</b>", 640, 150, 180, 70, "accent")
d.edge("f", "c1", via=[(730, 150), (730, 110), (560, 110)], straight=True)
d.edge("f", "c2", via=[(730, 220), (730, 260), (560, 260)], straight=True)
d.broker("k", 870, 110, 280, 150, [("t1", "sales.order.created")])
d.edge("f", "t1", via=[(820, 185), (880, 185)], straight=True)
d.box("no", "<b>cnx-navision</b> · a product in place of the application code", 320, 340, 460, 50, "no")
d.write()

# 496: partners
d = Diagram("496-naming-partners", "Most partners are profiles of an entry; few get a connector of their own", 1000, 420)
d.box("many", "<b>Hundreds of partners</b><br>EDI or partner API", 40, 80, 260, 90, "ext")
d.box("edi", "<b>edi-gateway</b> · <b>b2b-api</b><br>one profile per partner, keyed on a supplier number or carrier code", 380, 70, 560, 110, "accent")
d.edge("many", "edi")
d.box("one", "<b>Distributor</b><br>own API and protocol", 40, 260, 260, 90, "ext")
d.box("cnx", "<b>cnx-distributor</b><br>partner code from the vocabulary", 380, 260, 560, 90)
d.edge("cnx", "one")
d.write()

# 497: migration of legacy names
d = Diagram("497-naming-migration", "Legacy names move to the conventions with the changes that touch them", 1100, 340)
row(d, "m", [("<b>1</b> · Vocabularies declared, new components follow", "accent"), ("<b>2</b> · Legacy components in the catalog with their target names", "box"),
             ("<b>3</b> · Renamed when a change touches them, with an alias period", "box"), ("<b>4</b> · Legacy codes mapped to chain codes", "box")], 40, 90, 230, 120, 33)
d.box("cap", "Progress is the share of components under their target name, reported with the catalog", 40, 260, 1020, 40, "text")
d.write()

# 498: one language for codes
d = Diagram("498-naming-language", "One language for codes across the estate, recorded in the vocabularies", 960, 320)
d.box("ok", "<b>flow.sales.order.create</b><br>codes in one language", 40, 90, 400, 80, "accent")
d.box("no", "<b>flow.ventes.order.create</b><br>two languages in one name", 520, 90, 400, 80, "no")
d.box("cap", "Labels and documentation may stay in the language of the business; names follow the field names", 40, 220, 880, 50, "text")
d.write()

# 499: adoption order
d = Diagram("499-naming-adoption", "The order of adoption, from vocabularies to policies", 1100, 330)
row(d, "a", [("<b>Vocabularies</b><br>with owners", "accent"), ("<b>Qualifier and chain code rules</b>", "box"), ("<b>Linter</b><br>N5 in the pipelines", "box"),
             ("<b>Admission policy</b><br>role markers and codes", "box"), ("<b>Legacy mapped</b><br>rename procedure", "box")], 40, 100, 180, 110, 30)
d.box("cap", "Each step is done when the catalog shows it, not when a document announces it", 40, 260, 1020, 40, "text")
d.write()

# 450: qualifier in the name or in configuration?
d = Diagram("450-naming-qualifier-decision", "A country, region, entity or business line enters a name only when the thing differs", 1100, 470)
d.box("q1", "<b>Does the element differ for this scope?</b><br>its own system instance, rules or owner", 40, 70, 380, 90, "soft")
d.box("yes", "<b>Yes · in the name</b><br>on the role code of topics or on the domain segment", 560, 70, 480, 90, "accent")
d.box("ex1", "cnx-vega-sales · erp-fr.invoice.issued · billing-einvoicing-fr-flow", 560, 180, 480, 70, "box")
d.box("no", "<b>No · deployed in several places</b><br>cluster, namespace, labels, configuration or data", 40, 280, 380, 90)
d.box("ex2", "sales-flow in each regional cluster · company code in the message · region label", 560, 290, 480, 70, "box")
d.edge("q1", "yes", "yes")
d.edge("q1", "no", "no")
d.edge("yes", "ex1")
d.edge("no", "ex2")
d.write()

# 451: five situations of a group
d = Diagram("451-naming-group-situations", "Where the country, entity or business line goes, situation by situation", 1100, 520)
grid(d, "s", [
    ["<b>Situation</b>", "<b>Name</b>", "<b>Carried by</b>"],
    ["ERP instance per country", "cnx-vega-sales", "the application code"],
    ["One global ERP", "cnx-orion-sales", "company code in the data"],
    ["Sub-domain", "sales-returns-flow", "a business division"],
    ["Business lines, two processes", "sales-retail-flow", "the domain segment"],
    ["Country regulation", "billing-einvoicing-fr-flow", "qualifier after the process"],
    ["Same flow in three regions", "sales-flow", "the regional cluster"],
], 40, 60, [340, 380, 300], 62,
    kinds=[["box", "accent", "box"], ["box", "box", "box"], ["box", "box", "box"], ["box", "box", "box"], ["box", "accent", "box"], ["box", "box", "box"]])
d.write()

# 452: entity in the topic name or in the key
d = Diagram("452-naming-topic-entity", "The qualifier travels with the role code when the system differs, in the key when it does not", 1100, 470)
d.box("a", "<b>Two ERP instances</b>", 40, 60, 500, 44, "soft")
ys = vbroker(d, "k1", 230, 120, 310, [("t1", "erp-fr.invoice.issued"), ("t2", "erp-de.invoice.issued")], th=60, gap=50)
d.box("fr", "<b>cnx-vega-sales</b>", 40, ys[0] - 30, 160, 60)
d.box("de", "<b>cnx-helios-sales</b>", 40, ys[1] - 30, 160, 60)
d.edge("fr", "t1")
d.edge("de", "t2")
d.box("b", "<b>One global ERP</b>", 600, 60, 460, 44, "soft")
ys2 = vbroker(d, "k2", 740, 120, 320, [("t3", "erp.invoice.issued")], th=60)
d.box("g", "<b>cnx-orion-sales</b>", 600, ys2[0] - 30, 110, 60, "accent")
d.edge("g", "t3")
d.box("key", "company code in the key and a header", 740, 250, 320, 50, "text")
d.box("no", "<b>fr.erp.invoice.issued</b> · qualifier split from its system", 600, 390, 460, 50, "no")
d.write()

# 453: regional clusters and replication
d = Diagram("453-naming-regional-clusters", "Regional clusters keep topic names; replication may add the region alias", 1100, 480)
d.broker("emea", 40, 70, 300, 150, [("e1", "sales.order.created")], label="Kafka cluster · emea")
d.broker("apac", 40, 270, 300, 150, [("a1", "sales.order.created")], label="Kafka cluster · apac")
ys = vbroker(d, "grp", 700, 70, 360, [("g1", "erp-fr.invoice.issued"), ("g2", "emea.erp-fr.invoice.issued")], th=60, gap=60, label="Kafka cluster · group")
d.box("mm", "<b>Replication</b><br>from emea", 410, ys[0] - 10, 200, 90, "soft")
d.edge("e1", "mm", via=[(340, 150), (380, 150), (380, ys[0] + 35), (410, ys[0] + 35)], straight=True)
d.edge("mm", "g1", "identity policy", via=[(610, ys[0]), (720, ys[0])], straight=True)
d.edge("mm", "g2", "default policy", via=[(510, ys[0] + 80), (510, ys[1]), (720, ys[1])], straight=True, dashed=True)
d.box("res", "crm.customer.changed stays in its region, by a residency rule in the catalog", 410, 360, 650, 60, "text")
d.write()

# 454: group platform
d = Diagram("454-naming-group-platform", "A group platform with shared domains, subsidiary namespaces and regional clusters", 1100, 470)
d.box("cl", "integration-emea-prod", 40, 60, 1020, 380, "layer")
d.box("p", "<b>Platform</b> · kafka, gateway, policies", 20, 50, 980, 56, "soft", "cl")
d.box("n1", "<b>sales-flows</b><br>shared group domain", 20, 140, 300, 90, "box", "cl")
d.box("n2", "<b>system-orion</b><br>global ERP connectors", 20, 250, 300, 90, "box", "cl")
d.box("n3", "<b>sales-fr-flows</b><br>French subsidiary's own process", 360, 140, 300, 90, "accent", "cl")
d.box("n4", "<b>system-orion-fr</b><br>French ERP instance", 360, 250, 300, 90, "accent", "cl")
d.box("n5", "<b>catalog-flows</b><br>shared, no qualifier", 700, 140, 300, 90, "box", "cl")
d.box("n6", "Cluster names carry region and environment, never the entity", 700, 250, 300, 90, "text", "cl")
d.write()

# 455: chain codes in a group
d = Diagram("455-naming-group-chain-codes", "Group-wide codes for shared designs, entity prefixes for local ones", 1100, 380)
d.box("g", "<b>SAL-012</b> · web order capture<br>one design, group sales team", 40, 70, 460, 80, "accent")
for i, c in enumerate(["France", "Germany", "Spain"]):
    d.box(f"e{i}", f"runs in {c}<br>catalog attribute", 40 + i * 160, 220, 140, 70)
    d.edge("g", f"e{i}", via=[(110 + i * 160, 150), (110 + i * 160, 220)], straight=True)
d.box("l", "<b>FR-SAL-012</b><br>local design, French team", 600, 70, 460, 80)
d.box("r", "<b>FR-BIL-004</b><br>French e-invoicing regulation", 600, 210, 460, 80)
d.write()

# 500: five archetypes
d = Diagram("500-naming-archetypes", "What the qualifiers attach to in five archetypes", 1100, 460)
grid(d, "a", [
    ["<b>Archetype</b>", "<b>Qualifier in names</b>", "<b>In labels, data or clusters</b>"],
    ["One country", "none", "nothing to qualify"],
    ["One global ERP", "country regulations only", "company code in the data, region in clusters"],
    ["Subsidiaries with own systems", "entity on topics and local flows", "entity label, owners"],
    ["Several business lines", "line on separate processes", "line as a field when shared"],
    ["Regional hubs", "region on regional systems, mirror alias if imposed", "region in clusters, residency in the catalog"],
], 40, 60, [300, 340, 380], 64,
    kinds=[["accent", "box", "box"], ["box", "box", "box"], ["box", "box", "box"], ["box", "box", "box"], ["box", "box", "box"]])
d.write()

# 501: single-country company
d = Diagram("501-naming-archetype-single", "A single-country estate needs no qualifier", 1000, 300)
ids = row(d, "s", [("<b>web-api</b>", "box"), ("<b>sales-flow</b>", "accent"), ("<b>cnx-orion-sales</b>", "box")], 40, 90, 220, 70, 60)
d.box("erp", "<b>ERP</b>", 880, 90, 100, 70, "db")
d.edge("s2", "erp")
d.box("cap", "The qualifier arrives with the first thing that differs, usually a second ERP instance or a local regulation", 40, 210, 920, 50, "text")
d.write()

# 502: one global ERP
d = Diagram("502-naming-archetype-global-erp", "With one global ERP, the country travels in the data", 1100, 380)
d.box("erp", "<b>Orion</b> · global ERP<br>company codes FR, DE, ES", 40, 80, 240, 100, "db")
d.box("cnx", "<b>cnx-orion-sales</b>", 340, 100, 200, 60, "accent")
d.broker("k", 640, 60, 420, 140, [("t", "erp.invoice.issued")])
d.edge("cnx", "erp")
d.edge("cnx", "t")
d.box("key", "company code in the key and a header", 640, 210, 420, 40, "text")
d.box("reg", "<b>billing-einvoicing-fr-flow</b> · the only country in a name comes from a regulation", 340, 290, 720, 56)
d.write()

# 503: subsidiaries with their own systems
d = Diagram("503-naming-archetype-subsidiaries", "Where subsidiaries have their own systems, the qualifier follows each system", 1200, 440)
d.box("e1", "<b>Vega</b> · ERP FR", 40, 70, 160, 70, "db")
d.box("e2", "<b>Kepler</b> · ERP acq", 40, 260, 160, 70, "db")
d.box("c1", "<b>cnx-vega-sales</b>", 250, 75, 240, 60)
d.box("c2", "<b>cnx-kepler-sales</b>", 250, 265, 240, 60)
d.edge("c1", "e1")
d.edge("c2", "e2")
ys = vbroker(d, "k", 540, 60, 320, [("t1", "erp-fr.invoice.issued"), ("t2", "erp-acq.invoice.issued")], th=60, gap=110)
d.edge("c1", "t1")
d.edge("c2", "t2")
d.box("f", "<b>consolidation-flow</b><br>group flow, one schema", 930, 160, 230, 100, "accent")
d.edge("t1", "f", via=[(860, ys[0]), (1045, ys[0]), (1045, 160)], straight=True, color=BLUE, dashed=True)
d.edge("t2", "f", via=[(860, ys[1]), (1045, ys[1]), (1045, 260)], straight=True, color=BLUE, dashed=True)
d.write()

# 504: business lines
d = Diagram("504-naming-archetype-business-lines", "Across business lines, separate processes get names and shared ones get fields", 1000, 360)
d.box("r", "<b>sales-retail-flow</b><br>stock, card payment", 40, 70, 280, 80, "accent")
d.box("w", "<b>sales-wholesale-flow</b><br>credit, negotiated prices", 40, 190, 280, 80, "accent")
d.box("c", "<b>catalog-flow</b><br>shared, so businessLine is a field", 420, 130, 280, 80)
d.box("pos", "<b>cnx-pos-retail</b><br>the retail line's own system", 760, 70, 200, 80)
d.edge("r", "pos", via=[(320, 90), (760, 90)], straight=True)
d.box("cap", "One qualifier at most, the business line or the entity, as the group manages", 40, 300, 920, 40, "text")
d.write()

# 505: regional hubs
d = Diagram("505-naming-archetype-regional-hubs", "Regional hubs with regional systems, the same flows and mirrored topics", 1180, 480)
for i, (r, app) in enumerate([("emea", "orion"), ("apac", "lyra")]):
    y = 60 + i * 200
    d.box(f"h{i}", f"integration-{r}-prod", 40, y, 600, 170, "layer")
    d.box(f"f{i}", "<b>sales-flow</b>", 20, 50, 160, 60, "accent", f"h{i}")
    d.box(f"c{i}", f"<b>cnx-{app}-sales</b>", 210, 50, 200, 60, "box", f"h{i}")
    d.box(f"t{i}", "topic <b>sales.order.created</b>", 20, 120, 390, 40, "topic", f"h{i}")
    d.edge(f"f{i}", f"c{i}")
ys = vbroker(d, "g", 720, 90, 420, [("g0", "emea.sales.order.created"), ("g1", "apac.sales.order.created")], th=56, gap=110, label="Kafka cluster · group")
d.edge("t0", "g0", "mirrored", via=[(450, 200), (600, 200), (600, ys[0]), (740, ys[0])])
d.edge("t1", "g1", "mirrored", via=[(450, 400), (680, 400), (680, ys[1]), (740, ys[1])])
d.box("cap", "Every hub produces the topic, so the region alias keeps the two producers apart. Personal data is not mirrored.", 720, 410, 420, 60, "text")
d.write()


# 506: -api marks the entry; the API product takes the name of its contract
d = Diagram("506-naming-apis", "The entry is marked -api; the API product takes the name of its contract", 1240, 420)
d.box("partner", "<b>Partner</b>", 40, 120, 130, 60, "ext")
d.box("gw", "<b>API gateway</b><br>product <b>sales-orders</b> v1<br>POST /sales/v1/orders", 220, 105, 230, 90, "box")
d.box("entry", "<b>b2b-api</b><br>route api.b2b.order.receive", 500, 110, 250, 80, "accent")
d.box("flow", "<b>sales-flow</b>", 800, 120, 160, 60, "box")
d.box("cnx", "<b>cnx-orion-sales</b> contract v1<br>GET /v1/customers/{id}<br>= operation customer.read", 800, 270, 280, 80, "soft")
d.box("erp", "<b>Orion</b>", 1130, 285, 90, 50, "ext")
d.edge("partner", "gw")
d.edge("gw", "entry")
d.edge("entry", "flow")
d.edge("flow", "cnx", "customer.read", via=[(880, 180), (880, 270)])
d.edge("cnx", "erp")
d.box("no1", "-api marks entries only, never <b>cnx-orion-api</b>", 220, 270, 280, 40, "no")
d.box("no2", "never <b>erp-api</b> or <b>sap-rest-service</b>", 220, 330, 280, 40, "no")
d.box("cap", "The version lives in the path and the API product, never in the component name", 540, 380, 660, 30, "cap")
d.write()
