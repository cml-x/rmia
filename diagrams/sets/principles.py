"""Diagrams 100 to 144: one overview per family of principles, one diagram per principle, and a few section diagrams."""
from drawing import BLUE, INK, RED, Diagram

NEVER = dict(color=RED, dashed=True)
ASYNC = dict(color=BLUE, dashed=True)


def H(d, a, b, label="", y=None, **k):
    """A horizontal edge between two boxes of the same row."""
    ax, ay, aw, ah = d.at[a]
    bx, by, bw, bh = d.at[b]
    y = ay + ah / 2 if y is None else y
    pts = [(ax + aw, y), (bx, y)] if bx > ax else [(ax, y), (bx + bw, y)]
    d.edge(a, b, label, via=pts, straight=True, **k)


def V(d, a, b, label="", x=None, **k):
    """A vertical edge between two boxes of the same column."""
    ax, ay, aw, ah = d.at[a]
    bx, by, bw, bh = d.at[b]
    x = ax + aw / 2 if x is None else x
    pts = [(x, ay + ah), (x, by)] if by > ay else [(x, ay), (x, by + bh)]
    d.edge(a, b, label, via=pts, straight=True, **k)


def decision(name, title, subject, question, yes, no):
    """A question with two outcomes; yes and no are (label, kind) pairs."""
    d = Diagram(name, title, 900, 400)
    d.box("s", subject, 330, 60, 240, 50, "ext")
    d.box("q", question, 300, 150, 300, 60, "accent")
    d.box("yes", yes[0], 40, 280, 380, 84, yes[1])
    d.box("no", no[0], 480, 280, 380, 84, no[1])
    V(d, "s", "q")
    d.edge("q", "yes", "yes", via=[(300, 180), (230, 180), (230, 280)])
    d.edge("q", "no", "no", via=[(600, 180), (670, 180), (670, 280)])
    d.write()


# ---------------------------------------------------------------- A · Separation of responsibilities

d = Diagram("100-a-family-overview", "Family A gives each external dependency one place and one owner", 900, 330)
d.box("fmt", "<b>Emitter</b><br>its own format", 30, 90, 140, 64, "ext")
d.box("entry", "<b>Entry</b><br>translates (A1, A2)", 210, 90, 150, 64)
d.box("flow", "<b>Business flow</b><br>decides (A1)", 390, 90, 150, 64, "accent")
d.box("cnx", "<b>Connector</b><br>one access (A2, A3)", 570, 90, 160, 64)
d.box("sys", "<b>System</b>", 770, 84, 100, 76, "db")
d.box("own", "<b>A4</b> · each component, contract, trigger and access has a named owner who decides", 210, 230, 520, 50, "soft")
H(d, "fmt", "entry")
H(d, "entry", "flow")
H(d, "flow", "cnx")
H(d, "cnx", "sys")
for k, x in (("entry", 285), ("flow", 465), ("cnx", 650)):
    d.edge("own", k, via=[(x, 230), (x, 154)], straight=True, **ASYNC)
d.write()

d = Diagram("101-a1-translation-and-decision", "Under A1, adapters translate and the business flow decides", 900, 380)
d.box("seg", "<b>EDI segment</b><br>external format", 30, 90, 140, 64, "ext")
d.box("entry", "<b>edi-gateway</b><br>translates, decides nothing", 210, 90, 150, 64)
d.box("flow", "<b>sales-flow</b><br>decides, sees no external format", 400, 90, 150, 64, "accent")
d.box("cnx", "<b>cnx-erp</b><br>translates, retries a timeout", 590, 90, 150, 64)
d.box("erp", "<b>ERP</b>", 780, 84, 100, 76, "db")
d.box("biz", "<b>A business decision</b><br>cancel, choose, filter", 590, 290, 150, 56, "ext")
H(d, "seg", "entry")
H(d, "entry", "flow")
H(d, "flow", "cnx")
H(d, "cnx", "erp")
d.edge("flow", "seg", "never reads an external format", via=[(475, 154), (475, 230), (100, 230), (100, 154)], **NEVER)
V(d, "cnx", "biz", "never decides", **NEVER)
d.write()

d = Diagram("102-a2-one-translator-per-format", "With A2, one component translates each external format", 900, 380)
d.box("files", "<b>Distributor files</b><br>one external format", 30, 150, 160, 64, "ext")
d.box("entry", "<b>edi-gateway</b><br>the only translator of this format", 240, 150, 170, 64, "accent")
d.broker("bus", 460, 120, 240, 120, [("t1", "edi.orders.received")])
d.box("sales", "<b>sales-flow</b>", 740, 90, 130, 56)
d.box("bill", "<b>billing-flow</b>", 740, 218, 130, 56)
H(d, "files", "entry")
H(d, "entry", "t1", "publishes", **ASYNC)
d.edge("t1", "sales", via=[(684, 168), (715, 168), (715, 118), (740, 118)], **ASYNC)
d.edge("t1", "bill", via=[(684, 212), (715, 212), (715, 246), (740, 246)], **ASYNC)
d.edge("bill", "files", "never its own parser of the same file", via=[(805, 274), (805, 330), (110, 330), (110, 214)], **NEVER)
d.write()

d = Diagram("103-a3-single-access-point", "Under A3, each object of a system is reached through one connector", 900, 380)
d.box("sales", "<b>sales-flow</b>", 60, 80, 180, 50)
d.box("logi", "<b>logistics-flow</b>", 60, 160, 180, 50)
d.box("rep", "<b>Reporting</b>", 60, 280, 180, 56, "ext")
d.box("cnx", "<b>cnx-erp</b><br>read stock, create order<br>quota per caller", 380, 100, 180, 84, "accent")
d.broker("evt", 360, 200, 220, 86, [("t1", "erp.item.changed")])
d.box("erp", "<b>ERP</b>", 720, 96, 130, 92, "db")
d.edge("sales", "cnx", via=[(240, 105), (310, 105), (310, 125), (380, 125)])
d.edge("logi", "cnx", via=[(240, 185), (310, 185), (310, 160), (380, 160)])
H(d, "cnx", "erp", "the only path")
V(d, "cnx", "t1", "publishes", x=540, **ASYNC)
d.edge("t1", "rep", "subscribes", via=[(376, 253), (150, 253), (150, 280)], **ASYNC)
d.edge("rep", "erp", "never a direct read of the tables", via=[(240, 320), (785, 320), (785, 188)], **NEVER)
d.write()

d = Diagram("104-a4-explicit-ownership", "A4 gives a named owner to everything that can be changed", 900, 360)
for i, (thing, kind, owner) in enumerate([
        ("<b>cnx-erp</b><br>a component", "box", "<b>ERP team</b><br>decides its operations"),
        ("<b>sales.order.created</b><br>a contract", "soft", "<b>Sales team</b><br>approves who reads it"),
        ("<b>Monthly closing</b><br>a trigger", "box", "<b>Billing team</b><br>finance as business owner")]):
    d.box(f"t{i}", thing, 40 + i * 300, 80, 220, 56, kind)
    d.box(f"o{i}", owner, 40 + i * 300, 190, 220, 56, "accent")
    V(d, f"t{i}", f"o{i}", "owned by")
d.box("cons", "Consumers are consulted. They do not decide.", 40, 290, 820, 40, "ext")
d.write()

d = Diagram("105-a-one-change-one-place", "With family A at work, each kind of change lands in one place", 900, 360)
for i, (change, place) in enumerate([
        ("<b>A partner changes its format</b>", "<b>edi-gateway</b> only"),
        ("<b>A business rule changes</b>", "<b>sales-flow</b> only"),
        ("<b>The ERP is upgraded or replaced</b>", "<b>cnx-erp</b> only")]):
    d.box(f"c{i}", change, 40, 80 + i * 90, 300, 56, "ext")
    d.box(f"p{i}", place, 420, 80 + i * 90, 200, 56, "accent")
    H(d, f"c{i}", f"p{i}", "touches")
d.box("rest", "<b>Everything else</b><br>unchanged", 700, 80, 160, 236, "soft")
d.write()

# ---------------------------------------------------------------- B · Contracts and data

d = Diagram("108-b-family-overview", "In family B, components meet through contracts", 900, 370)
d.box("prov", "<b>Provider</b><br>its implementation stays private", 40, 100, 200, 64)
d.box("ctr", "<b>Published contract</b><br>operations, schemas, errors (B1)", 350, 100, 200, 64, "accent")
d.box("cons", "<b>Consumer</b>", 660, 100, 200, 64)
H(d, "prov", "ctr", "publishes")
H(d, "cons", "ctr", "depends on")
d.edge("cons", "prov", "never on the implementation", via=[(760, 100), (760, 62), (140, 62), (140, 100)], **NEVER)
for i, text in enumerate(["<b>B2</b> · written in the published language of a domain",
                          "<b>B3</b> · compatible in place, breaking beside",
                          "<b>B4</b> · one master system per piece of data"]):
    d.box(f"b{i}", text, 40 + i * 290, 270, 240, 56, "soft")
    x = 160 + i * 290
    d.edge("ctr", f"b{i}", via=[(450, 164), (450, 220), (x, 220), (x, 270)], **ASYNC)
d.write()

d = Diagram("109-b1-contracts-not-components", "Under B1, a consumer knows the contract and nothing behind it", 900, 320)
d.box("flow", "<b>sales-flow</b><br>consumer", 40, 100, 180, 64)
d.box("ctr", "<b>Contract of cnx-erp</b><br>read stock, create order", 330, 100, 220, 64, "accent")
d.box("cnx", "<b>cnx-erp</b><br>implementation", 660, 100, 200, 64)
d.box("cache", "<b>Cache table</b>", 700, 220, 120, 70, "db")
H(d, "flow", "ctr", "calls")
H(d, "ctr", "cnx", "realized by")
V(d, "cnx", "cache")
d.edge("flow", "cache", "never reads the table because it is faster", via=[(130, 164), (130, 255), (700, 255)], **NEVER)
d.write()

d = Diagram("110-b2-one-language-per-domain", "B2 sets one published language per domain, translated explicitly between domains", 900, 430)
d.box("ls", "Sales domain", 40, 70, 380, 130, "layer")
d.box("ll", "Logistics domain", 480, 70, 380, 130, "layer")
d.box("order", "<b>Order, Customer</b><br>as sales sees them", 80, 110, 240, 60, "soft")
d.box("ship", "<b>Shipment, ShipmentTracking</b><br>with the statuses of logistics", 520, 110, 240, 60, "soft")
d.box("flow", "<b>logistics-flow</b><br>translates an Order into a Shipment", 330, 250, 240, 64, "accent")
d.box("ent", "<b>One enterprise-wide Customer</b><br>two hundred optional fields", 330, 360, 240, 50, "ext")
d.edge("order", "flow", "reads", via=[(200, 170), (200, 282), (330, 282)], **ASYNC)
d.edge("flow", "ship", "writes", via=[(570, 282), (640, 282), (640, 170)])
V(d, "flow", "ent", "never", **NEVER)
d.write()

d = Diagram("111-b3-versions-side-by-side", "Under B3, a compatible change replaces in place and a breaking change runs beside", 1000, 340)
d.box("v1", "<b>v1 published</b>", 40, 90, 200, 56, "accent")
d.box("v11", "<b>v1.1</b><br>optional field added, in place", 320, 90, 240, 56)
d.box("bad", "<b>Field removed in place</b>", 660, 90, 240, 56, "ext")
d.box("v2", "<b>v2</b><br>runs beside v1", 40, 230, 200, 56, "soft")
d.box("use", "<b>Use of v1 measured</b><br>per consumer", 320, 230, 240, 56)
d.box("ret", "<b>v1 retired</b><br>when its use is zero", 660, 230, 240, 56)
H(d, "v1", "v11", "compatible")
H(d, "v11", "bad", "never", **NEVER)
V(d, "v1", "v2", "breaking")
H(d, "v2", "use")
H(d, "use", "ret")
d.write()

d = Diagram("112-b4-one-source-of-truth", "With B4, copies derive from the master and are never corrected locally", 900, 370)
d.box("erp", "<b>ERP</b><br>master of the item", 40, 126, 130, 92, "db")
d.box("cnx", "<b>cnx-erp</b>", 230, 144, 130, 56)
d.box("evt", "<b>erp.item.changed</b><br>the only producer is cnx-erp", 420, 140, 220, 64, "soft")
d.box("web", "<b>Web shop</b><br>local copy", 710, 90, 150, 56)
d.box("price", "<b>pricing-flow</b><br>local copy", 710, 220, 150, 56)
d.box("fix", "<b>A wrong price</b> is corrected in the ERP", 40, 290, 320, 50, "ext")
H(d, "erp", "cnx", "change")
H(d, "cnx", "evt", "publishes", **ASYNC)
d.edge("evt", "web", via=[(640, 160), (675, 160), (675, 118), (710, 118)], **ASYNC)
d.edge("evt", "price", via=[(640, 186), (675, 186), (675, 248), (710, 248)], **ASYNC)
d.edge("web", "evt", "never corrects its copy and republishes", via=[(785, 90), (785, 62), (530, 62), (530, 140)], **NEVER)
d.edge("fix", "erp", via=[(105, 290), (105, 218)], straight=True)
d.write()

decision("113-b3-compatible-or-breaking", "B3 asks whether this change is compatible",
         "<b>A change to a published contract</b>", "<b>Can every current consumer ignore it?</b>",
         ("<b>Compatible · released in place</b><br>an optional field, a new operation,<br>a relaxed constraint on input", "soft"),
         ("<b>Breaking · a new version beside the old one</b><br>a field removed or renamed, a tightened constraint,<br>a changed meaning", "box"))

# ---------------------------------------------------------------- C · Circulation

d = Diagram("115-c-family-overview", "In family C, calls go one way and everything else travels as events", 1000, 400)
d.box("entry", "<b>web-api</b>", 40, 90, 150, 60)
d.box("flow", "<b>sales-flow</b>", 250, 90, 150, 60)
d.box("cnx", "<b>cnx-erp</b>", 460, 90, 150, 60)
d.box("erp", "<b>ERP</b>", 690, 82, 110, 76, "db")
d.broker("bus", 250, 240, 360, 90, [("t1", "sales.order.created", 10, 140), ("t2", "erp.item.changed", 210, 140)])
d.box("c23", "Events by default (C2), carrying complete facts (C3)", 250, 338, 360, 30, "text")
d.box("store", "<b>Document store</b>", 840, 232, 130, 92, "db")
d.box("loop", "<b>The same event again</b><br>when nothing changed", 40, 250, 150, 56, "ext")
H(d, "entry", "flow", "C1")
H(d, "flow", "cnx", "C1")
H(d, "cnx", "erp", "C1")
d.edge("flow", "t1", "publishes", via=[(380, 150), (380, 270)], straight=True, **ASYNC)
d.edge("cnx", "t2", "publishes changes", via=[(535, 150), (535, 270)], straight=True, **ASYNC)
H(d, "t2", "store", "reference and fingerprint (C4)", **ASYNC)
H(d, "t1", "loop", "C5", **NEVER)
d.write()

d = Diagram("116-c1-allowed-and-forbidden-calls", "The four synchronous calls C1 forbids, on a real chain", 1000, 370)
d.box("entry", "<b>web-api</b>", 40, 100, 150, 60)
d.box("flow", "<b>sales-flow</b>", 270, 100, 150, 60, "accent")
d.box("cnx", "<b>cnx-erp</b>", 500, 100, 150, 60)
d.box("erp", "<b>ERP</b>", 760, 92, 110, 76, "db")
d.box("price", "<b>pricing-flow</b>", 200, 270, 170, 60)
d.box("wms", "<b>cnx-wms</b>", 500, 270, 150, 60)
H(d, "entry", "flow", "calls")
H(d, "flow", "cnx", "calls")
H(d, "cnx", "erp", "calls")
V(d, "flow", "price", "flow to flow", **NEVER)
V(d, "wms", "cnx", "connector to connector", **NEVER)
H(d, "wms", "price", "connector to flow", **NEVER)
d.edge("entry", "cnx", "entry to connector", via=[(115, 100), (115, 62), (575, 62), (575, 100)], **NEVER)
d.write()

decision("117-c2-synchronous-or-event", "Under C2, a synchronous call needs a reason",
         "<b>An exchange between two components</b>", "<b>Can the caller go on without the answer?</b>",
         ("<b>An event</b><br>warehouse preparation, loyalty points,<br>the item description read for every order", "soft"),
         ("<b>A synchronous call, justified in the catalog</b><br>the order confirmation the customer waits for,<br>a payment authorization, a scarce stock", "box"))

d = Diagram("118-c3-complete-fact-or-notification", "With C3, a complete fact saves a read of the source per subscriber", 900, 370)
d.box("erp", "<b>ERP</b>", 50, 216, 110, 84, "db")
d.box("cnx", "<b>cnx-erp</b>", 40, 84, 130, 56)
d.box("full", "<b>erp.item.changed</b><br>code, name, unit, price group, status", 250, 80, 380, 64, "soft")
d.box("copy", "<b>Web shop</b><br>updates its copy", 700, 84, 160, 56)
d.box("bare", "<b>erp.item.changed</b><br>item code only", 250, 226, 380, 64, "ext")
d.box("cons", "<b>Subscriber</b><br>must ask for the rest", 700, 230, 160, 56)
V(d, "erp", "cnx", "change")
H(d, "cnx", "full", **ASYNC)
H(d, "full", "copy", **ASYNC)
H(d, "bare", "cons")
d.edge("cons", "erp", "one read of the source per event and per subscriber", via=[(780, 286), (780, 340), (105, 340), (105, 300)], **NEVER)
d.write()

d = Diagram("119-c4-large-volumes-by-reference", "Under C4, the file is stored aside and the event carries its reference", 900, 370)
d.box("file", "<b>Partner file</b><br>40,000 lines", 40, 100, 160, 64, "ext")
d.box("entry", "<b>edi-gateway</b>", 260, 100, 150, 64, "accent")
d.box("store", "<b>Document store</b>", 500, 66, 140, 92, "db")
d.box("evt", "<b>Event</b><br>reference and fingerprint", 480, 220, 200, 56, "soft")
d.box("flow", "<b>logistics-flow</b><br>reads the file as a stream", 730, 220, 150, 56)
H(d, "file", "entry")
d.edge("entry", "store", "stores", via=[(410, 118), (500, 118)], straight=True)
d.edge("entry", "evt", "publishes", via=[(410, 146), (445, 146), (445, 248), (480, 248)], **ASYNC)
H(d, "evt", "flow", **ASYNC)
d.edge("flow", "store", "fetches", via=[(805, 220), (805, 112), (640, 112)])
d.edge("entry", "flow", "never the file itself as a message", via=[(320, 164), (320, 330), (805, 330), (805, 276)], **NEVER)
d.write()

d = Diagram("120-c5-no-event-loop", "Under C5, a connector does not republish its own writes", 900, 350)
d.box("erp", "<b>ERP</b>", 60, 84, 120, 88, "db")
d.box("cnx", "<b>cnx-erp</b><br>recognizes the writes it made", 260, 90, 200, 76, "accent")
d.box("evt", "<b>erp.item.changed</b>", 680, 90, 190, 76, "soft")
d.box("flow", "<b>catalog-flow</b><br>ignores an event equal<br>to the state it has", 680, 244, 190, 76)
d.edge("erp", "cnx", "", via=[(180, 128), (260, 128)], straight=True, both=True)
d.edge("cnx", "evt", "a real change", via=[(460, 108), (680, 108)], straight=True, **ASYNC)
d.edge("cnx", "evt", "never its own write again", via=[(460, 148), (680, 148)], straight=True, **NEVER)
V(d, "evt", "flow", **ASYNC)
d.edge("flow", "cnx", "writes a correction", via=[(680, 282), (360, 282), (360, 166)])
d.write()

d = Diagram("121-c1-estate-waiting-on-itself", "Without C1, a cycle of calls makes the estate wait on itself", 1000, 340)
d.box("sales", "<b>sales-flow</b><br>holds threads, waits for a price", 50, 110, 190, 64)
d.box("price", "<b>pricing-flow</b><br>times out and retries", 320, 110, 190, 64)
d.box("cnx", "<b>cnx-erp</b><br>holds its threads", 590, 110, 190, 64)
d.box("erp", "<b>ERP</b><br>slow", 850, 98, 110, 88, "db")
d.box("note", "Each retry adds load where the slowdown started.", 320, 260, 460, 40, "ext")
H(d, "sales", "price", "1 calls", **NEVER)
H(d, "price", "cnx", "2 calls")
H(d, "cnx", "erp", "3 slow")
d.edge("cnx", "sales", "4 calls back to check a discount", via=[(685, 174), (685, 226), (145, 226), (145, 174)], **NEVER)
d.write()

# ---------------------------------------------------------------- D · Triggering

d = Diagram("123-d-trigger-ownership", "In family D, each trigger belongs to one role, is declared, watched and run once", 1000, 430)
for i, (trigger, role, kind) in enumerate([
        ("<b>External stimulus</b><br>a request, a file received,<br>a file fetched at a regular pace", "<b>Entry</b>", "box"),
        ("<b>Business calendar</b><br>a monthly closing,<br>an effective date", "<b>Business flow</b>", "accent"),
        ("<b>Change in a system</b><br>a new price,<br>an item changed", "<b>Connector</b>", "box")]):
    d.box(f"t{i}", trigger, 60 + i * 320, 70, 240, 84, "ext")
    d.box(f"r{i}", role, 60 + i * 320, 220, 240, 56, kind)
    V(d, f"t{i}", f"r{i}", "belongs to (D1)")
d.box("rules", "<b>D2</b> declared outside the code · <b>D3</b> alert when it does not come · <b>D4</b> one execution per trigger", 60, 340, 880, 50, "soft")
for i in range(3):
    d.edge(f"r{i}", "rules", via=[(180 + i * 320, 276), (180 + i * 320, 340)], straight=True, **ASYNC)
d.write()

d = Diagram("124-d1-who-owns-the-trigger", "D1 puts the schedule of the business in the flow and the pace of acquisition in the entry", 900, 360)
d.box("cal", "<b>Monthly closing</b><br>first day of the month, 2 a.m.", 40, 80, 220, 64, "ext")
d.box("bill", "<b>billing-flow</b><br>owns the schedule", 340, 80, 190, 64, "accent")
d.box("cnx", "<b>cnx-erp</b><br>extraction, invoice creation", 620, 80, 200, 64)
d.box("bad", "<b>The closing schedule</b><br>coded in the connector", 620, 240, 200, 64, "ext")
d.box("srv", "<b>Partner server</b><br>fetched every fifteen minutes", 40, 240, 220, 64, "ext")
d.box("entry", "<b>edi-gateway</b><br>owns the pace of acquisition", 340, 240, 190, 64)
H(d, "cal", "bill", "triggers")
H(d, "bill", "cnx", "calls")
V(d, "cnx", "bad", "never", **NEVER)
H(d, "srv", "entry", "triggers")
d.write()

d = Diagram("125-d2-declared-trigger", "Under D2, a trigger is declared outside the code", 900, 370)
d.box("flow", "<b>billing-flow</b>", 40, 130, 190, 60)
d.box("decl", "<b>Trigger declaration</b><br><br>Type: time<br>Owner: billing flow, finance<br>Window: first day, 2 a.m. to 5 a.m.<br>Time zone: head office<br>Volume: tens of thousands of lines<br>Systems called: cnx-erp", 320, 70, 270, 180, "accent")
d.box("cat", "<b>Catalog</b><br>read by everyone", 680, 80, 180, 60, "soft")
d.box("alert", "<b>Absence alert</b><br>its deadline comes from the window", 680, 180, 180, 60)
d.box("bad", "<b>A schedule known only from the code</b>", 40, 290, 320, 44, "ext")
H(d, "flow", "decl", "declares")
d.edge("decl", "cat", via=[(590, 110), (680, 110)], straight=True)
d.edge("decl", "alert", via=[(590, 210), (680, 210)], straight=True)
d.edge("flow", "bad", "never", via=[(135, 190), (135, 290)], straight=True, **NEVER)
d.write()

d = Diagram("126-d3-absence-is-an-event", "With D3, someone is told when an expected trigger does not come", 1000, 320)
d.box("win", "<b>Window opens</b><br>2:00 a.m., first day", 40, 100, 200, 60)
d.box("exp", "<b>Closing expected</b><br>nothing starts", 290, 100, 200, 60, "ext")
d.box("dead", "<b>Deadline</b><br>2:15 a.m.", 540, 100, 180, 60, "accent")
d.box("alert", "<b>Alert</b><br>finance, billing on-call", 770, 100, 190, 60, "soft")
d.box("bad", "<b>No error anywhere</b><br>noticed days later by the business", 520, 230, 220, 60, "ext")
H(d, "win", "exp")
H(d, "exp", "dead")
H(d, "dead", "alert")
V(d, "dead", "bad", "without D3", **NEVER)
d.write()

d = Diagram("127-d4-one-execution-per-trigger", "D4 with three instances, one trigger and one processing", 900, 340)
d.box("trig", "<b>Closing</b><br>2 a.m.", 40, 140, 170, 70, "ext")
d.box("i1", "<b>Instance 1</b> · takes the lease", 310, 70, 220, 50, "accent")
d.box("i2", "<b>Instance 2</b> · skips", 310, 150, 220, 50)
d.box("i3", "<b>Instance 3</b> · skips", 310, 230, 220, 50)
d.box("one", "<b>One closing</b>", 660, 70, 200, 50)
d.box("bad", "<b>Three closings</b><br>without a lease", 660, 222, 200, 66, "ext")
d.edge("trig", "i1", via=[(210, 158), (260, 158), (260, 95), (310, 95)])
d.edge("trig", "i2", via=[(210, 175), (310, 175)], straight=True)
d.edge("trig", "i3", via=[(210, 192), (260, 192), (260, 255), (310, 255)])
H(d, "i1", "one")
H(d, "i3", "bad", "never", **NEVER)
d.write()

decision("128-d1-calendar-or-pace", "D1 decides who owns a schedule",
         "<b>A schedule appears in a design</b>", "<b>Does the business care when it runs?</b>",
         ("<b>A business calendar</b><br>owned by the business flow<br>a monthly closing, a price that starts at midnight", "soft"),
         ("<b>A technical pace of acquisition</b><br>owned by the entry<br>a partner server fetched every fifteen minutes", "box"))

# ---------------------------------------------------------------- E · Reliability

d = Diagram("129-e-family-overview", "Family E covers what happens to a message on a bad day", 1000, 420)
d.box("msg", "<b>Message</b><br>with its business key", 40, 100, 150, 60)
d.box("proc", "<b>Processing</b>", 250, 100, 160, 60, "accent")
d.box("ok", "<b>One effect</b><br>whatever the number of runs (E1)", 490, 100, 220, 60)
d.box("retry", "<b>Retry</b><br>at one level (E4)", 250, 220, 160, 60)
d.box("errq", "<b>Error queue</b><br>alert to the owner (E3)", 490, 220, 220, 60)
d.box("replay", "<b>Replay</b><br>the owner decides", 790, 220, 160, 60)
H(d, "msg", "proc")
H(d, "proc", "ok", "succeeds")
V(d, "proc", "retry", "fails")
H(d, "retry", "errq", "still fails")
H(d, "errq", "replay")
d.edge("replay", "proc", "safe, same key", via=[(870, 220), (870, 62), (330, 62), (330, 100)], **ASYNC)
for i, text in enumerate(["<b>E2</b> · a batch goes on past a bad item and reports it",
                          "<b>E5</b> · a wait has an owner and a deadline",
                          "<b>E6</b> · copies are compared with their master"]):
    d.box(f"x{i}", text, 40 + i * 310, 340, 290, 50, "soft")
d.write()

d = Diagram("130-e1-replay-without-duplicate", "Under E1, the same business key gives the same invoice", 900, 380)
d.box("first", "<b>Create invoice</b><br>customer 204, November", 40, 80, 210, 60, "ext")
d.box("again", "<b>The closing is restarted</b><br>same customer, same period", 40, 200, 210, 60, "ext")
d.box("cnx", "<b>cnx-erp</b><br>looks up the key first", 350, 135, 200, 70, "accent")
d.box("new", "<b>Invoice created</b>", 660, 80, 200, 60)
d.box("same", "<b>Existing invoice returned</b>", 660, 200, 200, 60)
d.box("dup", "<b>A second invoice</b>", 660, 300, 200, 50, "ext")
d.edge("first", "cnx", via=[(250, 110), (300, 110), (300, 155), (350, 155)])
d.edge("again", "cnx", via=[(250, 230), (300, 230), (300, 185), (350, 185)])
d.edge("cnx", "new", "key unknown", via=[(550, 155), (605, 155), (605, 110), (660, 110)])
d.edge("cnx", "same", "key known", via=[(550, 185), (605, 185), (605, 230), (660, 230)])
d.edge("cnx", "dup", "never", via=[(450, 205), (450, 325), (660, 325)], **NEVER)
d.write()

d = Diagram("131-e2-partial-failure", "With E2, one bad line does not stop the batch", 900, 360)
d.box("file", "<b>Order file</b><br>200 lines", 40, 120, 160, 64, "ext")
d.box("flow", "<b>sales-flow</b><br>line by line", 270, 120, 180, 64, "accent")
d.box("ok", "<b>199 orders created</b>", 560, 70, 300, 50)
d.box("rej", "<b>1 line refused</b> · unknown item, told to the partner", 560, 140, 300, 50)
d.box("rep", "<b>Report</b> · received 200, processed 199, rejected 1", 560, 250, 300, 50, "soft")
d.box("bad", "<b>The whole file rejected</b><br>for one line", 240, 270, 240, 56, "ext")
H(d, "file", "flow")
d.edge("flow", "ok", via=[(450, 140), (505, 140), (505, 95), (560, 95)])
d.edge("flow", "rej", via=[(450, 165), (560, 165)], straight=True)
d.edge("rej", "rep", via=[(710, 190), (710, 250)], straight=True)
V(d, "flow", "bad", "never", **NEVER)
d.write()

d = Diagram("132-e3-no-silent-loss", "Under E3, a message that fails stays visible and can be replayed", 1000, 320)
d.box("fail", "<b>A message fails</b><br>after the retries", 40, 100, 190, 60, "ext")
d.box("errq", "<b>Error queue of the domain</b><br>the message with its reason", 290, 100, 240, 60, "accent")
d.box("alert", "<b>Alert to the owner</b><br>with a link to the message", 590, 100, 210, 60)
d.box("replay", "<b>Replay</b>", 860, 100, 110, 60, "soft")
d.box("bad", "<b>Written to a log</b><br>then acknowledged and forgotten", 40, 230, 190, 60, "ext")
H(d, "fail", "errq")
H(d, "errq", "alert")
H(d, "alert", "replay")
V(d, "fail", "bad", "never", **NEVER)
d.write()

d = Diagram("133-e4-error-handled-by-the-right-role", "E4 sends each error to the role that understands it", 1000, 370)
for i, (role, kind, err) in enumerate([
        ("<b>web-api</b><br>returns what is invalid to the emitter", "box", "<b>Missing delivery address</b>"),
        ("<b>sales-flow</b><br>compensates the steps already done", "accent", "<b>Order creation failed</b><br>after the stock was reserved"),
        ("<b>cnx-erp</b><br>retries once, then reports", "box", "<b>Timeout of the ERP</b>")]):
    d.box(f"r{i}", role, 40 + i * 320, 90, 270, 64, kind)
    d.box(f"e{i}", err, 40 + i * 320, 250, 270, 60, "ext")
    V(d, f"e{i}", f"r{i}", "handled by")
d.edge("e1", "r2", "a connector never compensates", via=[(630, 265), (655, 265), (655, 200), (720, 200), (720, 154)], **NEVER)
d.write()

d = Diagram("134-e5-wait-with-owner-and-deadline", "Under E5, a wait is written down, with a deadline and an action", 1000, 340)
d.box("flow", "<b>sales-flow</b><br>sends order response 4711", 40, 100, 200, 70)
d.box("wait", "<b>Wait recorded</b><br>acknowledgment of response 4711<br>deadline 2 hours, owner: sales", 310, 100, 280, 70, "accent")
d.box("ack", "<b>Acknowledgment arrives</b> · the wait is closed", 680, 80, 290, 50)
d.box("late", "<b>Deadline passed</b> · alert, then resend", 680, 150, 290, 50, "soft")
d.box("bad", "<b>Awaited forever</b>, held in memory", 310, 250, 280, 50, "ext")
H(d, "flow", "wait", "records")
d.edge("wait", "ack", via=[(590, 118), (635, 118), (635, 105), (680, 105)])
d.edge("wait", "late", via=[(590, 152), (635, 152), (635, 175), (680, 175)])
V(d, "wait", "bad", "never", **NEVER)
d.write()

d = Diagram("135-e6-reconciliation", "With E6, the copies are compared with the master every night", 1100, 350)
d.box("erp", "<b>ERP</b><br>master of prices", 40, 116, 130, 92, "db")
d.box("pub", "<b>Published prices</b>", 280, 80, 190, 56)
d.box("till", "<b>Till prices</b>", 280, 200, 190, 56)
d.box("rec", "<b>Nightly reconciliation</b><br>compares master and copies", 570, 130, 230, 70, "accent")
d.box("alert", "<b>Gap above the threshold</b><br>alert to the owner of the copy", 870, 130, 200, 70, "soft")
d.edge("erp", "pub", via=[(170, 145), (225, 145), (225, 108), (280, 108)], **ASYNC)
d.edge("erp", "till", via=[(170, 180), (225, 180), (225, 228), (280, 228)], **ASYNC)
d.edge("pub", "rec", via=[(470, 108), (520, 108), (520, 150), (570, 150)])
d.edge("till", "rec", via=[(470, 228), (520, 228), (520, 180), (570, 180)])
d.edge("erp", "rec", "master", via=[(105, 208), (105, 310), (685, 310), (685, 200)])
H(d, "rec", "alert")
d.write()

d = Diagram("136-e4-retries-multiply", "Under E4, retries at every level multiply and retries at one level do not", 900, 340)
for i, (k, label) in enumerate([("a", "<b>web-api</b><br>3 attempts"), ("b", "<b>sales-flow</b><br>3 attempts"), ("c", "<b>cnx-erp</b><br>3 attempts")]):
    d.box(k, label, 40 + i * 220, 80, 160, 60, "ext")
d.box("x", "<b>ERP</b><br>3 × 3 × 3 = 27 calls", 700, 80, 170, 60, "ext")
H(d, "a", "b", **NEVER)
H(d, "b", "c", **NEVER)
H(d, "c", "x", **NEVER)
for i, (k, label, kind) in enumerate([("a2", "<b>web-api</b><br>no retry", "box"), ("b2", "<b>sales-flow</b><br>no retry", "box"), ("c2", "<b>cnx-erp</b><br>1 retry", "accent")]):
    d.box(k, label, 40 + i * 220, 220, 160, 60, kind)
d.box("x2", "<b>ERP</b> · 2 calls at most", 700, 220, 170, 60)
H(d, "a2", "b2")
H(d, "b2", "c2")
H(d, "c2", "x2")
d.write()

# ---------------------------------------------------------------- F · Governance

d = Diagram("138-f-family-overview", "Family F keeps the estate declared, checked by machines and compared with what really runs", 1000, 420)
d.box("decl", "<b>Declarations</b><br>in the same change as the code", 40, 185, 230, 64)
d.box("cat", "<b>Catalog</b><br>components, contracts,<br>triggers, accesses (F1)", 380, 175, 240, 84, "accent")
d.box("chk", "<b>Automatic checks</b> (F2)", 380, 70, 240, 50)
d.box("auth", "<b>Design authority</b><br>derogations (F6)", 730, 62, 230, 64)
d.box("dep", "<b>Deployed and authorized</b><br>only what is declared", 730, 185, 230, 64)
d.box("trace", "<b>Traces</b><br>by chain identifier (F3)", 730, 320, 230, 60)
d.box("obs", "<b>Observed map</b><br>compared with the declared one (F4)", 380, 320, 240, 60, "soft")
d.box("f5", "<b>F5</b> · the same principles,<br>whatever the products", 40, 320, 230, 60, "soft")
H(d, "decl", "cat")
V(d, "cat", "chk", "read by")
H(d, "chk", "auth", "the rest", y=95)
H(d, "cat", "dep")
V(d, "dep", "trace", "observed")
H(d, "trace", "obs")
V(d, "obs", "cat", "gaps")
d.write()

d = Diagram("139-f1-declared-or-nonexistent", "Under F1, what is not declared is neither deployed nor authorized", 900, 330)
d.box("chg", "<b>One change</b><br>the flow, its topics, its accesses,<br>its catalog entry", 40, 90, 240, 80)
d.box("cat", "<b>Versioned catalog</b>", 370, 90, 200, 80, "accent")
d.box("dep", "<b>Deployed and authorized</b>", 660, 90, 200, 80)
d.box("bad", "<b>An access opened by hand</b><br>\"temporarily\"", 370, 240, 200, 60, "ext")
H(d, "chg", "cat")
H(d, "cat", "dep", "allows")
d.edge("bad", "dep", "refused", via=[(570, 270), (760, 270), (760, 170)], **NEVER)
d.write()

decision("140-f2-machine-or-authority", "With F2, people decide only what machines cannot check",
         "<b>A rule of the model</b>", "<b>Can a machine check it?</b>",
         ("<b>Checked automatically at every change</b><br>call permissions, compatible schemas,<br>declared triggers, named owners", "soft"),
         ("<b>Decided by the design authority</b><br>a new system, a new published language,<br>a derogation, an outgoing path", "box"))

d = Diagram("141-f3-end-to-end-traceability", "F3 carries one identifier from the trigger to the effect", 1000, 320)
d.box("entry", "<b>web-api</b><br>creates the identifier", 40, 90, 170, 64, "accent")
d.box("flow", "<b>sales-flow</b>", 260, 90, 140, 64)
d.box("evt", "<b>sales.order.created</b><br>identifier in the headers", 450, 90, 230, 64, "soft")
d.box("wms", "<b>cnx-wms</b>", 730, 90, 120, 64)
d.box("sys", "<b>WMS</b>", 890, 82, 80, 80, "db")
d.box("trace", "<b>One trace</b> · the chain rebuilt from the web shop to the warehouse", 40, 230, 810, 50, "soft")
H(d, "entry", "flow")
H(d, "flow", "evt", **ASYNC)
H(d, "evt", "wms", **ASYNC)
H(d, "wms", "sys")
for k, x in (("entry", 125), ("flow", 330), ("evt", 565), ("wms", 790)):
    d.edge(k, "trace", via=[(x, 154), (x, 230)], straight=True, **ASYNC)
d.write()

d = Diagram("142-f4-declared-and-observed-map", "Under F4, the declared map is compared with the observed one", 1000, 400)
d.box("decl", "<b>Declared map</b><br>from the catalog", 40, 90, 250, 64, "soft")
d.box("cmp", "<b>Continuous comparison</b>", 375, 90, 250, 64, "accent")
d.box("obs", "<b>Observed map</b><br>from the traffic", 710, 90, 250, 64)
H(d, "decl", "cmp")
H(d, "obs", "cmp")
for i, (text, kind) in enumerate([
        ("<b>Observed, not declared</b><br>investigate, then declare or close", "ext"),
        ("<b>Declared, never observed</b><br>propose removal to its owner", "box"),
        ("<b>Observed at a very different rate</b><br>review capacity and quotas", "box")]):
    d.box(f"g{i}", text, 40 + i * 320, 270, 280, 70, kind)
    x = 180 + i * 320
    d.edge("cmp", f"g{i}", via=[(500, 154), (500, 212), (x, 212), (x, 270)], **(NEVER if i == 0 else {}))
d.write()

d = Diagram("143-f5-technology-neutrality", "With F5, the principles stay and the mechanisms change", 900, 330)
d.box("p", "<b>Principles</b><br>A3, C1, D4, E3", 40, 130, 190, 70, "accent")
d.box("map", "<b>Mapping table</b><br>one mechanism per principle", 320, 130, 240, 70, "soft")
d.box("now", "<b>One implementation</b><br>network rules, call permissions,<br>a lease, an error queue", 650, 70, 220, 80)
d.box("next", "<b>Another implementation</b><br>other products, same table to fill", 650, 200, 220, 70, "ext")
H(d, "p", "map")
d.edge("map", "now", via=[(560, 150), (605, 150), (605, 110), (650, 110)])
d.edge("map", "next", via=[(560, 180), (605, 180), (605, 235), (650, 235)], dashed=True)
d.write()

d = Diagram("144-f6-explicit-derogation", "Under F6, a derogation is written, dated and reviewed", 1000, 350)
d.box("dep", "<b>A departure</b><br>from a must principle", 40, 90, 190, 70, "ext")
d.box("der", "<b>Derogation</b><br>principle, reason, approval,<br>date, review date", 280, 90, 230, 70, "accent")
d.box("reg", "<b>Register</b>", 560, 90, 150, 70, "soft")
d.box("rev", "<b>Review date</b>", 760, 90, 200, 70)
d.box("bad", "<b>Known only to the team</b><br>that built it", 40, 250, 190, 60, "ext")
for i, text in enumerate(["<b>Renewed</b>", "<b>Closed</b>", "<b>Turned into a project</b>"]):
    d.box(f"o{i}", text, 330 + i * 220, 250, 190, 60)
H(d, "dep", "der")
H(d, "der", "reg")
H(d, "reg", "rev")
V(d, "dep", "bad", "never", **NEVER)
d.edge("rev", "o0", via=[(860, 160), (860, 205), (425, 205), (425, 250)])
d.edge("rev", "o1", via=[(860, 160), (860, 205), (645, 205), (645, 250)])
d.edge("rev", "o2", via=[(860, 160), (860, 250)], straight=True)
d.write()
