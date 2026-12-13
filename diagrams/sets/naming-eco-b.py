"""Diagrams 540 to 569: naming by ecosystem, message queues and SAP."""
import drawing
from drawing import BLUE, INK, RED, Diagram

drawing.KIND["no"] = drawing.FONT + f"fillColor=#ffffff;strokeColor={RED};fontColor={INK};dashed=1;"
drawing.KIND["queue"] = drawing.FONT + f"fillColor=#ffffff;strokeColor={INK};strokeWidth=2;fontColor={INK};"
drawing.KIND["mid"] = drawing.FONT + f"fillColor=none;strokeColor=none;fontColor={INK};align=left;verticalAlign=middle;"
drawing.KIND["inside"] = drawing.FONT + f"fillColor=#f4f4f4;strokeColor=#8d8d8d;fontColor={INK};dashed=1;verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontStyle=1;"


def qm(d, id, label, x, y, w, h, queues):
    """A queue manager, vhost or broker holding queues stacked from top to bottom."""
    top = 14 + round(12 * d.scale * 1.3)
    d.box(id, label, x, y, w, h, "broker")
    th = (h - top - 12 - (len(queues) - 1) * 12) // len(queues)
    for i, (qid, name) in enumerate(queues):
        d.box(qid, f"queue <b>{name}</b>", 16, top + i * (th + 12), w - 32, th, "queue", parent=id)


# ── Message queues ───────────────────────────────────────────────────────────

# 540: queues are the private transport of a connector, topics are shared between domains
d = Diagram("540-mq-private-transport", "A queue is the private transport of one connector; domains meet on Kafka topics", 1000, 420)
d.box("wms", "<b>Atlas</b> · WMS<br>speaks IBM MQ only", 30, 90, 150, 70, "ext")
qm(d, "qm", "Queue manager qm-atlas", 230, 70, 280, 130, [("q1", "wms.shipment.dispatched")])
d.box("cnx", "<b>cnx-atlas</b>", 560, 100, 150, 60, "accent")
d.broker("k", 560, 250, 400, 110, [("t1", "wms.shipment.dispatched", 160, 220)])
d.box("flow", "<b>logistics-flow</b>", 790, 100, 170, 60, "box")
d.edge("wms", "q1")
d.edge("q1", "cnx")
d.edge("cnx", "t1", "publishes", via=[(700, 160), (700, 250)], color=BLUE)
d.edge("t1", "flow", "consumes", via=[(875, 250), (875, 160)], color=BLUE, dashed=True)
d.box("note", "Only cnx-atlas reads the queue. Every other component reads the topic.", 30, 260, 480, 60, "text")
d.write()

# 541: a bridged queue and its topic share one name
d = Diagram("541-mq-queue-anatomy", "A queue carries the same name as the topic it feeds", 960, 360)
for i, (seg, q) in enumerate([("wms", "System, the source of the fact"), ("shipment", "Object of the published language"), ("dispatched", "Event, as a past participle")]):
    d.box(f"s{i}", f"<b>{seg}</b>", 40 + i * 300, 80, 260, 56, "accent" if i == 0 else "box")
    d.box(f"q{i}", q, 40 + i * 300, 150, 260, 50, "text")
d.box("q", "queue <b>wms.shipment.dispatched</b> on qm-atlas", 40, 240, 420, 56, "queue")
d.box("t", "topic <b>wms.shipment.dispatched</b> on Kafka", 520, 240, 400, 56, "topic")
d.edge("q", "t", "cnx-atlas bridges, same name")
d.write()

# 542: request and reply queues of one operation
d = Diagram("542-mq-request-reply", "A synchronous exchange over MQ takes one request queue and one reply queue per operation", 1000, 380)
d.box("cnx", "<b>cnx-atlas</b><br>operation stock.read", 30, 100, 190, 170, "accent")
qm(d, "qm", "Queue manager qm-atlas", 290, 70, 380, 200, [("req", "wms.stock.read.request"), ("rep", "wms.stock.read.reply")])
d.box("wms", "<b>Atlas</b> · WMS", 790, 100, 170, 170, "ext")
ry, py = d.at["req"][1] + d.at["req"][3] // 2, d.at["rep"][1] + d.at["rep"][3] // 2
d.edge("cnx", "req", "1", via=[(220, ry), (306, ry)], straight=True)
d.edge("req", "wms", "2", via=[(654, ry), (790, ry)], straight=True)
d.edge("wms", "rep", "3", via=[(790, py), (654, py)], straight=True)
d.edge("rep", "cnx", "4", via=[(306, py), (220, py)], straight=True)
d.box("n", "The correlation identifier travels in the message header. The operation of the contract, stock.read, is the middle of both queue names.", 30, 300, 930, 50, "text")
d.write()

# 543: the backout queue belongs to the broker, the error topic to the domain
d = Diagram("543-mq-backout-and-dlq", "A poison message stops in the backout queue; a failed business event goes to the domain's error topic", 1180, 420)
qm(d, "qm", "Queue manager qm-atlas", 30, 70, 360, 220, [("q", "wms.shipment.dispatched"), ("bq", "wms.shipment.dispatched.backout")])
d.box("cnx", "<b>cnx-atlas</b>", 460, 90, 150, 60, "accent")
d.broker("k", 680, 70, 470, 220, [("t", "wms.shipment.dispatched", 16, 260), ("dlq", "logistics.dlq", 292, 162)])
d.edge("q", "cnx")
d.edge("cnx", "t", "publishes", color=BLUE)
d.edge("q", "bq", "", color=RED, dashed=True)
d.box("n", "Red marks a message still unreadable after the backout threshold. The backout queue is the connector's technical problem; logistics.dlq holds the events logistics-flow could not process.", 30, 320, 1120, 60, "text")
d.write()

# 544: queue managers, vhosts and regions
d = Diagram("544-mq-managers-regions", "A queue manager is named after the system instance it serves, a shared one after its region", 1000, 400)
d.box("h1", "<b>Dedicated to a system instance</b>", 40, 70, 440, 40, "text")
d.box("a", "<b>qm-atlas</b><br>the WMS called Atlas", 40, 120, 200, 70, "box")
d.box("b", "<b>qm-atlas</b>, <b>qm-boreal</b><br>two WMS, two application codes", 260, 120, 220, 70, "box")
d.box("h2", "<b>Shared hub</b>", 540, 70, 420, 40, "text")
d.box("c", "<b>qm-emea</b><br>regional hub, several systems", 540, 120, 200, 70, "box")
d.box("e", "vhost <b>wms</b> on RabbitMQ<br>one per system instance", 760, 120, 200, 70, "box")
d.box("x1", "never <b>qm-logistics-team</b>", 40, 240, 280, 44, "no")
d.box("x2", "never <b>qm-prod-atlas</b>, as the environment is the host", 340, 240, 340, 44, "no")
d.box("x3", "never <b>qm-atlas-v2</b>", 700, 240, 260, 44, "no")
d.box("n", "Channels follow the queue manager pair they link, as in <b>atlas.to.emea</b>, read from sender to receiver", 40, 320, 920, 44, "text")
d.write()

# 545: AMQP exchange, routing key and the connector's own queue
d = Diagram("545-mq-amqp-exchange", "On AMQP the exchange takes the source, the routing key the fact, the queue its consumer", 1060, 400)
d.box("tms", "<b>TMS</b><br>publishes on AMQP", 30, 150, 160, 70, "ext")
d.box("ex", "exchange <b>tms.events</b>", 250, 150, 220, 70, "box")
d.box("q1", "queue <b>cnx-tms.shipments</b>", 590, 90, 260, 56, "queue")
d.box("cnx", "<b>cnx-tms</b>", 900, 90, 130, 56, "accent")
d.box("q2", "never <b>logistics-flow.shipments</b>, since domains read the Kafka topic", 590, 230, 440, 56, "no")
d.edge("tms", "ex")
d.edge("ex", "q1", "routing key shipment.tracked", via=[(530, 185), (530, 118)])
d.edge("q1", "cnx")
d.box("n", "Exchange and routing key read together give the topic name <b>tms.shipment.tracked</b>", 30, 320, 1000, 40, "text")
d.write()

# ── SAP ──────────────────────────────────────────────────────────────────────

# 550: SAP names stay inside the connector
d = Diagram("550-sap-inside-the-connector", "SAP's own names stay inside the connector; outside, only the published language", 1060, 440)
d.box("sap", "<b>Orion</b><br>SAP S/4HANA", 30, 160, 170, 80, "ext")
d.box("in", "Inside <b>cnx-orion-sales</b>", 250, 70, 400, 280, "inside")
d.box("i1", "IDoc <b>DEBMAS07</b>, <b>MATMAS05</b>", 20, 50, 360, 40, "box", "in")
d.box("i2", "BAPI <b>BAPI_CUSTOMER_GETDETAIL2</b>", 20, 105, 360, 40, "box", "in")
d.box("i3", "RFC destination, logical system, partner profile", 20, 160, 360, 40, "box", "in")
d.box("i4", "OData service, CDS view", 20, 215, 360, 40, "box", "in")
d.box("o1", "operation <b>customer.read</b>", 720, 230, 300, 56, "accent")
d.box("o2", "topic <b>erp.customer.changed</b>", 720, 100, 300, 56, "topic")
d.edge("sap", "in")
d.edge("i1", "o2", color=BLUE, via=[(690, 140), (690, 128)])
d.edge("o1", "i2", "called by sales-flow", via=[(690, 258), (690, 195)])
d.box("n", "Replace SAP and only the inside of the box changes", 30, 380, 980, 40, "text")
d.write()

# 551: application code for the instance, role code for consumers, never the product
d = Diagram("551-sap-system-code", "The application code names the instance, the role code what consumers read; the product names neither", 1000, 360)
d.box("ok", "<b>orion</b> · cnx-orion-sales · topic erp.item.changed", 40, 80, 440, 56, "accent")
d.box("ok2", "<b>vega</b>, <b>helios</b> · two instances, topics erp-fr, erp-de", 40, 160, 440, 56, "box")
d.box("no1", "<b>sap</b> · cnx-sap-sales · sap.item.changed", 520, 80, 440, 56, "no")
d.box("no2", "<b>s4</b>, <b>ecc</b> · a release in the name", 520, 160, 440, 56, "no")
d.box("n", "After a migration, the left column renames only the connectors of the new instance and keeps every topic; the right column renames every topic, access and dashboard", 40, 250, 920, 60, "text")
d.write()

# 552: IDoc message types map to published-language events and operations
d = Diagram("552-sap-idoc-mapping", "IDoc message types map to events and operations of the published language", 1000, 400)
rows = [("Outbound <b>MATMAS</b>", "topic <b>erp.item.changed</b>"), ("Outbound <b>DEBMAS</b>", "topic <b>erp.customer.changed</b>"),
        ("Inbound <b>ORDERS</b> (ORDERS05)", "operation <b>order.create</b>"), ("Outbound <b>INVOIC</b>", "topic <b>erp.invoice.issued</b>")]
for i, (a, b) in enumerate(rows):
    d.box(f"a{i}", a, 40, 70 + i * 74, 320, 54, "ext")
    d.box(f"b{i}", b, 600, 70 + i * 74, 340, 54, "topic" if "topic" in b else "accent")
    if i == 2:
        d.edge(f"b{i}", f"a{i}")
    else:
        d.edge(f"a{i}", f"b{i}")
d.box("n", "Each arrow is a route of the connector that owns the object set; the basic type and its version (MATMAS05) are its configuration", 40, 360, 900, 30, "text")
d.write()

# 553: configuration objects of SAP and their place
d = Diagram("553-sap-configuration", "SAP configuration objects keep SAP's naming and live in the connector's configuration", 1000, 380)
cells = [("Logical system", "<b>PRDCLNT100</b>", "SAP convention, kept"), ("RFC destination", "<b>CNX_ORION_SALES</b>", "the connector name, in SAP's case"),
         ("Partner profile", "partner <b>CNXORISAL</b> (10 chars)", "derived, recorded in the catalog"), ("Port", "<b>CNX_ORION_SALES</b>", "same as the destination")]
for i, (a, b, c) in enumerate(cells):
    d.box(f"a{i}", f"<b>{a}</b>", 40, 70 + i * 66, 220, 50, "box")
    d.box(f"b{i}", b, 280, 70 + i * 66, 320, 50, "soft")
    d.box(f"c{i}", c, 620, 70 + i * 66, 340, 50, "mid")
d.box("n", "Values are illustrative; the client number and system ID come from the SAP landscape", 40, 340, 920, 30, "text")
d.write()

# 554: organizational units of SAP are data in a global instance
d = Diagram("554-sap-org-units", "Company codes, sales organizations and plants travel as data, never as names", 1000, 400)
d.box("erp", "<b>Orion</b>, one global instance<br>company codes 1000 (FR), 2000 (DE)", 40, 80, 300, 80, "ext")
d.box("cnx", "<b>cnx-orion-sales</b>", 400, 95, 180, 56, "accent")
d.box("t", "topic <b>erp.order.changed</b><br>key: company code + order number<br>header: companyCode=2000", 640, 70, 320, 110, "topic")
d.edge("erp", "cnx")
d.edge("cnx", "t", color=BLUE)
d.box("no", "never <b>erp.order.changed.1000</b> or <b>cnx-orion-1000</b>", 40, 230, 480, 50, "no")
d.box("ok", "Separate instances per country give <b>cnx-vega-sales</b>, <b>cnx-helios-sales</b>, see the generic examples", 540, 230, 420, 50, "box")
d.write()

# 555: extraction and change capture from SAP
d = Diagram("555-sap-change-capture", "An extraction from SAP publishes under the published language, whatever the extractor", 1000, 360)
d.box("cds", "CDS view <b>I_PRODUCT</b><br>or ODP extractor", 40, 90, 240, 70, "ext")
d.box("cnx", "<b>cnx-orion-stock</b><br>route cnx.orion.item.capture", 340, 90, 260, 70, "accent")
d.box("t", "topic <b>erp.item.changed</b>", 660, 97, 300, 56, "topic")
d.edge("cds", "cnx")
d.edge("cnx", "t", color=BLUE)
d.box("n", "The extractor name is recorded in the connector's catalog entry; consumers never see it", 40, 240, 920, 40, "text")
d.write()
