"""Builds the diagrams of RMIA as .drawio files, next to this script, then runs every script in sets/.
Usage: python build-diagrams.py"""
import os
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from drawing import BLUE, INK, RED, Diagram


def kafka(d, id, x, y, w, h, topics, label="Kafka cluster", parent="1", top=46):
    """A Kafka cluster with its topics below the label: (id, name) spread evenly, or (id, name, x, width)."""
    d.box(id, label, x, y, w, h, "broker", parent)
    slot = (w - 20) / len(topics)
    for i, t in enumerate(topics):
        tx, tw = (t[2], t[3]) if len(t) == 4 else (10 + i * slot + 6, slot - 12)
        d.box(t[0], f"topic <b>{t[1]}</b>", tx, top, tw, h - top - 10, "topic", id)

# 01: the three layers and the event bus
d = Diagram("01-layered-model", "The three layers of the model and the event bus", 1220, 650)
COLS = [(50, "a"), (300, "b"), (550, "c")]
for (x, k), label in zip(COLS, ["<b>Partner</b><br>EDI messages, files", "<b>Web and mobile applications</b>", "<b>Internal applications</b>"]):
    d.box("em" + k, label, x, 60, 220, 50, "ext")
d.box("entries", "Entries", 30, 150, 760, 110, "layer")
d.box("flows", "Business flows", 30, 290, 760, 110, "layer")
d.box("cnx", "Connectors", 30, 430, 760, 110, "layer")
for (x, k), label in zip(COLS, ["Entry<br>partner orders", "Entry<br>web orders", "Entry<br>internal requests"]):
    d.box("en" + k, label, x - 30, 45, 220, 50, "box", "entries")
d.box("f1", "<b>Business flow</b><br>order capture", 145, 45, 220, 50, "accent", "flows")
d.box("f2", "<b>Business flow</b><br>billing", 395, 45, 220, 50, "accent", "flows")
for (x, k), label, system in zip(COLS, ["Connector<br>ERP orders", "Connector<br>WMS stock", "Connector<br>CRM customers"], ["ERP", "WMS", "CRM"]):
    d.box("c" + k, label, x - 30, 45, 220, 50, "box", "cnx")
    d.box("s" + k, f"<b>{system}</b>", x + 50, 575, 120, 60, "db")
    d.edge("c" + k, "s" + k)
    d.edge("em" + k, "en" + k)
d.box("bus", "Kafka cluster", 960, 110, 230, 450, "broker")
for k, name, layer in [("t-en", "edi.orders.received", "entries"), ("t-fl", "sales.order.created", "flows"), ("t-cx", "erp.item.changed", "cnx")]:
    d.box(k, f"topic <b>{name}</b>", 15, d.at[layer][1] + 27 - 110, 200, 56, "topic", "bus")
d.box("bus-note", "Durable, asynchronous transport of events, commands and documents by reference", 960, 572, 230, 60, "text")
d.edge("ena", "f1", via=[(160, 280), (230, 280)])
d.edge("enb", "f1", via=[(360, 280), (300, 280)])
d.edge("enc", "f2", via=[(660, 280), (550, 280)])
d.edge("f1", "ca", via=[(230, 420), (160, 420)])
d.edge("f1", "cb", via=[(300, 420), (410, 420)])
d.edge("f2", "cc", via=[(550, 420), (660, 420)])
for layer, topic, label in [("entries", "t-en", "publish"), ("flows", "t-fl", "publish, subscribe"), ("cnx", "t-cx", "changes, commands")]:
    y = d.at[layer][1] + 55
    d.edge(layer, topic, label, via=[(791, y), (975, y)], color=BLUE, dashed=True, both=layer != "entries", straight=True)
d.write()

# 02: the single direction of synchronous calls
d = Diagram("02-synchronous-direction", "Synchronous calls follow one direction", 1000, 360)
d.box("entry", "<b>Entry</b>", 40, 120, 160, 60)
d.box("flow", "<b>Business flow</b>", 300, 120, 160, 60, "accent")
d.box("cnx", "<b>Connector</b>", 560, 120, 160, 60)
d.box("sys", "<b>System</b>", 820, 110, 140, 80, "db")
d.box("flow2", "Another business flow", 300, 270, 160, 60, "ext")
d.edge("entry", "flow", "calls")
d.edge("flow", "cnx", "calls")
d.edge("cnx", "sys", "calls")
d.edge("entry", "cnx", "never", via=[(120, 75), (640, 75)], color=RED, dashed=True)
d.edge("cnx", "flow", "never", via=[(640, 225), (420, 225)], color=RED, dashed=True)
d.edge("flow", "flow2", "never", via=[(340, 200), (340, 250)], color=RED, dashed=True)
d.write()

# 03: the anatomy of an integration chain, with the triggers each role owns
d = Diagram("03-integration-chain-anatomy", "Anatomy of an integration chain, with the owner of each trigger", 1320, 520)
d.box("t-req", "<b>Request or file</b><br>sent by an emitter", 40, 70, 200, 56, "ext")
d.box("t-poll", "<b>File fetched</b><br>from a partner, at intervals", 260, 70, 200, 56, "ext")
d.box("t-time", "<b>Business schedule</b><br>closing, effective date", 520, 70, 220, 56, "ext")
d.box("t-change", "<b>Data change</b><br>in the system", 1080, 430, 200, 56, "ext")
d.box("entry", "<b>Entry</b><br>acquisition, translation", 40, 270, 420, 70)
d.box("flow", "<b>Business flow</b><br>decision, waits", 520, 270, 220, 70, "accent")
d.box("cnx", "<b>Connector</b><br>translation, effect", 840, 270, 220, 70)
d.box("sys", "<b>System</b>", 1130, 265, 120, 80, "db")
kafka(d, "bus", 40, 400, 1020, 104, [("t-orders", "edi.orders.received", 110, 560), ("t-items", "erp.item.changed", 760, 250)],
      "Kafka cluster · the fifth trigger, the event, is born here")
d.edge("t-req", "entry", via=[(140, 126), (140, 270)])
d.edge("t-poll", "entry", via=[(360, 126), (360, 270)])
d.edge("t-time", "flow")
d.edge("entry", "flow", "command")
d.edge("flow", "cnx", "call")
d.edge("cnx", "sys", "effect")
d.edge("t-change", "cnx", via=[(1180, 430), (1180, 385), (1000, 385), (1000, 340)])
d.edge("entry", "t-orders", "publishes", via=[(250, 340), (250, 446)], color=BLUE, dashed=True)
d.edge("t-orders", "flow", "subscribes", via=[(630, 446), (630, 340)], color=BLUE, dashed=True)
d.edge("cnx", "t-items", "publishes changes", via=[(900, 340), (900, 446)], color=BLUE, dashed=True)
d.write()

# 30: the reference implementation as a whole
d = Diagram("30-reference-implementation-map", "Where each mechanism sits in the reference implementation", 1320, 700)
d.box("consumers", "<b>Web, mobile, partners</b>", 40, 60, 260, 50, "ext")
d.box("gw", "<b>API gateway</b><br>north-south traffic", 40, 140, 260, 56)
d.box("cluster", "Kubernetes cluster · service mesh with mutual TLS, deny by default", 20, 220, 900, 310, "layer")
d.box("en", "<b>Entries</b><br>Camel, one per channel", 20, 50, 260, 60, "box", "cluster")
d.box("fl", "<b>Business flows</b><br>Camel, one application per domain", 320, 50, 260, 60, "accent", "cluster")
d.box("cx", "<b>Connectors</b><br>Camel, one per system", 620, 50, 260, 60, "box", "cluster")
kafka(d, "kafka", 20, 124, 860, 100, [("t-en", "edi.orders.received", 10, 240), ("t-fl", "sales.order.created", 310, 240),
                                      ("t-cx", "erp.item.changed", 610, 240)], "Kafka cluster · schema registry · one error queue per domain", "cluster")
d.box("base", "<b>Common foundation</b> · Camel starter, Kamelets, published-language schemas", 20, 238, 860, 50, "box", "cluster")
d.box("egress", "<b>Egress gateway</b><br>fixed address", 960, 262, 150, 56)
d.box("erp", "<b>ERP</b>", 1160, 252, 120, 76, "db")
d.box("git", "<b>Git</b><br>code and declarations", 40, 570, 220, 56)
d.box("pol", "<b>Policies as code</b><br>Kyverno or OPA", 330, 570, 220, 56, "soft")
d.box("argo", "<b>Argo CD</b><br>aligns the cluster on Git", 620, 570, 220, 56)
d.box("cat", "<b>Catalog</b><br>generated from Git and labels", 960, 570, 260, 56)
d.edge("consumers", "gw")
d.edge("gw", "en")
d.edge("en", "fl", "calls")
d.edge("fl", "cx", "calls")
d.edge("cx", "egress", via=[(900, 300), (960, 300)], straight=True)
d.edge("egress", "erp")
for k, x in [("en", 170), ("fl", 470), ("cx", 770)]:
    d.edge(k, "t-" + k, via=[(x, 330), (x, 390)], color=BLUE, dashed=True, both=True, straight=True)
d.edge("git", "pol", "checked by")
d.edge("pol", "argo", "then")
d.edge("argo", "cluster", "deploys", via=[(730, 570), (730, 531)], straight=True)
d.edge("git", "cat", "generates", via=[(150, 626), (150, 670), (1090, 670), (1090, 626)], color=BLUE, dashed=True)
d.write()

# 31: the five triggers, their owner, single execution and absence watch
d = Diagram("31-trigger-typology", "Five triggers with their owner, single execution and absence watch", 1320, 580)
for x, w, label in [(40, 240, "Trigger"), (340, 240, "Owner"), (640, 300, "Single execution"), (1000, 280, "Absence watch")]:
    d.box("h" + str(x), f"<b>{label}</b>", x, 60, w, 30, "text")
ROWS = [
    ("Request", "Entry", "box", "One replica handles each request", "Traffic far below its usual level"),
    ("File", "Entry", "box", "Single consumer and a shared idempotent registry", "Expected file missing at its deadline"),
    ("Time", "Business flow", "accent", "Leader lease, or a job that forbids concurrent runs", "Run not started or not finished in its window"),
    ("Event", "Subscribing flow", "accent", "Consumer group with one consumer per partition", "Consumer lag above a threshold"),
    ("Data change", "Connector of the system", "box", "Single consumer and a persisted resume point", "No change over a period that always has some"),
]
for i, (trig, owner, kind, once, absence) in enumerate(ROWS):
    y = 100 + i * 90
    d.box(f"t{i}", f"<b>{trig}</b>", 40, y, 240, 60, "ext")
    d.box(f"o{i}", owner, 340, y, 240, 60, kind)
    d.box(f"s{i}", once, 640, y, 300, 60, "soft")
    d.box(f"a{i}", absence, 1000, y, 280, 60)
    d.edge(f"t{i}", f"o{i}")
    d.edge(f"o{i}", f"s{i}")
    d.edge(f"s{i}", f"a{i}")
d.write()

# 32: the API gateway exposes entries only
d = Diagram("32-api-gateway", "The API gateway exposes entries, never connectors", 1200, 480)
d.box("gw", "<b>API gateway</b><br><br>authentication<br>quota per consumer<br>routing per version<br>developer portal", 300, 70, 200, 280, "accent")
for i, label in enumerate(["<b>Web shop</b>", "<b>Mobile application</b>", "<b>Partner</b>"]):
    d.box(f"c{i}", label, 40, 80 + i * 100, 180, 56, "ext")
    d.edge(f"c{i}", "gw", via=[(220, 108 + i * 100), (300, 108 + i * 100)], straight=True)
d.box("cl", "Cluster", 580, 50, 580, 390, "layer")
d.box("e1", "Web entry · version 1", 20, 40, 220, 56, "box", "cl")
d.box("e2", "Web entry · version 2", 20, 120, 220, 56, "box", "cl")
d.box("e3", "Partner entry", 20, 200, 220, 56, "box", "cl")
d.box("fl", "<b>Business flow</b>", 300, 120, 240, 56, "box", "cl")
d.box("cx", "<b>Connector</b>", 300, 280, 240, 56, "box", "cl")
d.edge("gw", "e1", "/v1", via=[(500, 118), (600, 118)], straight=True)
d.edge("gw", "e2", "/v2", via=[(500, 198), (600, 198)], straight=True)
d.edge("gw", "e3", via=[(500, 278), (600, 278)], straight=True)
d.edge("e1", "fl")
d.edge("e2", "fl")
d.edge("e3", "fl", via=[(840, 278), (930, 278), (930, 226)])
d.edge("fl", "cx", via=[(1040, 226), (1040, 330)], straight=True)
d.edge("gw", "cx", "never exposed", via=[(400, 350), (400, 410), (1000, 410), (1000, 386)], color=RED, dashed=True)
d.write()

# 33: the service mesh between namespaces and toward the ERP
d = Diagram("33-service-mesh", "In the service mesh, every call is identified and allowed explicitly", 1320, 600)
d.box("ns1", "sales-flows", 40, 80, 300, 150, "layer")
d.box("f1", "<b>sales-flow</b>", 20, 50, 260, 56, "accent", "ns1")
d.box("ns2", "ecommerce-flows", 40, 300, 300, 150, "layer")
d.box("f2", "<b>catalog-flow</b>", 20, 50, 260, 56, "box", "ns2")
d.box("ns3", "system-erp", 480, 80, 400, 370, "layer")
d.box("cx", "<b>cnx-erp</b>", 20, 60, 200, 60, "box", "ns3")
d.box("pol", "<b>Authorization policy</b>, in the namespace of the connector<br>sales-flow: GET /stocks, POST /orders<br>catalog-flow: GET /stocks", 20, 160, 360, 80, "soft", "ns3")
d.box("deny", "Empty policy, so everything else is refused", 20, 270, 360, 56, "box", "ns3")
d.box("egress", "<b>Egress gateway</b><br>fixed address", 960, 190, 160, 60)
d.box("erp", "<b>ERP</b>", 1170, 180, 120, 80, "db")
d.box("other", "Any other workload", 40, 500, 280, 56, "ext")
d.edge("f1", "cx", "mutual TLS · GET, POST", via=[(320, 158), (500, 158)], straight=True)
d.edge("f2", "cx", "mutual TLS · GET only", via=[(320, 378), (400, 378), (400, 185), (500, 185)])
d.edge("cx", "egress", "only identity allowed out", via=[(700, 170), (820, 170), (820, 220), (960, 220)])
d.edge("egress", "erp")
d.edge("other", "erp", "refused", via=[(320, 528), (1230, 528), (1230, 260)], color=RED, dashed=True)
d.write()

# 34: one producer per topic, schemas checked, named consumer groups
d = Diagram("34-event-bus", "An event bus with one producer per topic and named consumers", 1320, 520)
d.box("reg", "<b>Schema registry</b><br>backward compatibility enforced", 340, 60, 300, 56)
d.box("cx", "<b>cnx-erp</b><br>the only producer", 40, 200, 200, 60)
d.box("kafka", "Kafka cluster", 300, 160, 380, 300, "broker")
d.box("topic", "topic <b>erp.item.changed</b><br>key = item code · retention allows replay", 20, 40, 340, 64, "topic", "kafka")
d.box("dlq", "<b>Error queue of the domain</b><br>watched, replayable", 20, 220, 340, 60, "topic", "kafka")
d.box("g1", "catalog-flow.items", 760, 100, 260, 56)
d.box("g2", "wms-flow.items", 760, 200, 260, 56)
d.box("g3", "reporting.items", 760, 300, 260, 56)
d.box("bad", "A second producer", 40, 320, 200, 56, "ext")
d.edge("cx", "topic", "publishes")
d.edge("reg", "topic", "schema checked", color=BLUE, dashed=True)
d.edge("topic", "g1", via=[(640, 220), (700, 220), (700, 128), (760, 128)])
d.edge("topic", "g2", "consumer groups", via=[(640, 230), (760, 230)], straight=True)
d.edge("topic", "g3", via=[(640, 240), (700, 240), (700, 328), (760, 328)])
d.edge("g3", "dlq", "after retries", via=[(890, 356), (890, 410), (660, 410)])
d.edge("bad", "topic", "no write right", via=[(240, 348), (490, 348), (490, 264)], color=RED, dashed=True)
d.write()

# 35: inside a system connector
d = Diagram("35-camel-connectors", "Inside a system connector", 1320, 520)
d.box("fl", "<b>Business flows</b>", 40, 100, 200, 60, "accent")
d.box("vault", "<b>Vault</b><br>ERP account, read<br>by the connector only", 40, 300, 200, 60)
d.box("cn", "cnx-erp · namespace system-erp", 320, 60, 560, 380, "layer")
d.box("ops", "<b>Operations</b><br>read stock, create order", 20, 40, 240, 60, "box", "cn")
d.box("tr", "<b>Translation</b><br>ERP format to published language", 290, 40, 250, 60, "box", "cn")
d.box("cdc", "<b>Change capture</b><br>publishes erp.item.changed", 20, 130, 240, 60, "box", "cn")
d.box("prot", "<b>Protection</b><br>quota per caller, cache,<br>retries, circuit breaker", 290, 130, 250, 90, "soft", "cn")
d.box("erp", "<b>ERP</b>", 1000, 180, 140, 90, "db")
d.box("other", "Another connector or a business flow", 1000, 60, 280, 56, "ext")
kafka(d, "bus", 1000, 340, 280, 110, [("t-items", "erp.item.changed")])
d.edge("fl", "ops", "calls", via=[(240, 130), (340, 130)], straight=True)
d.edge("vault", "cn", "", via=[(240, 330), (320, 330)], color=BLUE, dashed=True, straight=True)
d.edge("ops", "tr")
d.edge("tr", "prot")
d.edge("prot", "erp", "one account", via=[(860, 235), (1000, 235)], straight=True)
d.edge("cdc", "t-items", via=[(460, 250), (460, 420), (1016, 420)], color=BLUE, dashed=True)
d.edge("cn", "other", "never calls", via=[(880, 88), (1000, 88)], color=RED, dashed=True, straight=True)
d.write()

# 36: orchestration inside a domain, choreography between domains
d = Diagram("36-camel-business-flows", "Orchestration inside a domain, choreography between domains", 1320, 520)
d.box("l1", "<b>Inside the sales domain</b> · orchestration", 40, 60, 420, 30, "text")
d.box("l2", "<b>Between domains</b> · choreography", 520, 60, 600, 30, "text")
d.box("fl", "<b>Business flow</b><br>order capture", 120, 110, 240, 60, "accent")
d.box("ca", "Connector<br>WMS stock", 40, 300, 130, 56)
d.box("cb", "Connector<br>ERP orders", 185, 300, 130, 56)
d.box("cc", "Connector<br>payment", 330, 300, 130, 56)
d.edge("fl", "ca", "1 reserve", via=[(180, 170), (180, 250), (105, 250), (105, 300)])
d.edge("fl", "cb", "2 create", via=[(250, 170), (250, 300)], straight=True)
d.edge("fl", "cc", "3 pay", via=[(300, 170), (300, 250), (395, 250), (395, 300)])
d.edge("fl", "ca", "compensate", via=[(120, 140), (60, 140), (60, 300)], color=BLUE, dashed=True)
kafka(d, "bus", 520, 180, 760, 104, [("t-orders", "sales.order.created")])
d.edge("fl", "t-orders", "publishes", via=[(360, 140), (600, 140), (600, 226)], color=BLUE, dashed=True)
for i, label in enumerate(["Logistics flow<br>prepare the shipment", "Billing flow<br>invoice", "Loyalty flow<br>credit points"]):
    x = 560 + i * 250
    d.box(f"s{i}", label, x, 340, 220, 60)
    d.edge("t-orders", f"s{i}", "subscribes" if i == 0 else "", via=[(x + 110, 274), (x + 110, 340)], color=BLUE, dashed=True, straight=True)
d.edge("fl", "s0", "never a synchronous call", via=[(360, 160), (480, 160), (480, 470), (670, 470), (670, 400)], color=RED, dashed=True)
d.write()

# 37: what an entry does at the border
d = Diagram("37-camel-entries", "An entry at the border validates, normalizes and correlates", 1320, 500)
d.box("en", "Entries · one channel per emitter", 340, 50, 520, 330, "layer")
for i, label in enumerate(["<b>Web shop</b> · REST,<br>through the API gateway", "<b>Carrier</b> · SFTP", "<b>Distributor</b> · EDI"]):
    d.box(f"ch{i}", label, 40, 80 + i * 100, 220, 56, "ext")
    d.edge(f"ch{i}", "en", via=[(260, 108 + i * 100), (340, 108 + i * 100)], straight=True)
d.box("v", "<b>Validate</b><br>schema, mandatory fields", 20, 40, 220, 56, "box", "en")
d.box("n", "<b>Normalize</b><br>to the published language", 20, 130, 220, 56, "box", "en")
d.box("c", "<b>Correlation identifier</b><br>created when absent", 20, 220, 220, 56, "box", "en")
d.box("p", "Profile per emitter<br>format variant, quota", 270, 40, 230, 56, "soft", "en")
d.box("r", "No business rule", 270, 130, 230, 56, "ext", "en")
d.edge("v", "n")
d.edge("n", "c")
d.box("fl", "<b>Business flow</b><br>synchronous call", 960, 90, 240, 56, "accent")
kafka(d, "bus", 960, 190, 260, 116, [("t-orders", "edi.orders.received")])
d.box("rej", "Invalid input returned<br>to the emitter with its reason", 360, 420, 300, 56)
d.edge("en", "fl", "calls", via=[(860, 118), (960, 118)], straight=True)
d.edge("en", "t-orders", "publishes", via=[(860, 266), (976, 266)], color=BLUE, dashed=True, straight=True)
d.edge("en", "rej", "invalid", via=[(510, 380), (510, 420)], straight=True)
d.write()

# 38: the common foundation every application inherits
d = Diagram("38-common-foundation", "The common foundation every application inherits", 1320, 540)
d.box("st", "<b>Camel starter</b><br>error queue, correlation identifier, traces,<br>metrics, logs without personal data, secrets", 40, 70, 360, 90, "soft")
d.box("km", "<b>Kamelets</b><br>read an SFTP server, call an OAuth2 API,<br>publish with a schema", 480, 70, 360, 90, "soft")
d.box("sc", "<b>Published-language schemas</b><br>Customer, Item, Order,<br>stored in the registry", 920, 70, 360, 90, "soft")
d.box("bar", "Every application inherits the starter, configures Kamelets and references schemas, never copies them", 40, 220, 1240, 40)
for k, x in [("st", 220), ("km", 660), ("sc", 1100)]:
    d.edge(k, "bar", via=[(x, 160), (x, 220)], straight=True)
APPS = [("a0", "cnx-erp", "box"), ("a1", "sales-flow", "accent"), ("a2", "edi-gateway", "box"), ("a3", "A new project", "ext")]
for i, (k, label, kind) in enumerate(APPS):
    x = 40 + i * 320
    d.box(k, f"<b>{label}</b>", x, 310, 280, 56, kind)
    d.edge("bar", k, via=[(x + 140, 260), (x + 140, 310)], straight=True)
for i, label in enumerate(["connectors/<br>cnx-erp, cnx-wms", "flows/<br>sales-flow, logistics-flow", "entries/<br>web-api, edi-gateway", "foundation/<br>kamelets, schemas, starter"]):
    d.box(f"r{i}", label, 40 + i * 320, 440, 280, 56, "ext")
d.box("rl", "<b>Repository layout</b>", 40, 400, 400, 30, "text")
d.write()

# 39: GitOps and policies, then the five locks toward the ERP
d = Diagram("39-kubernetes-gitops", "Git, policies and the five locks toward the ERP", 1320, 590)
STEPS = [("git", "<b>Git</b><br>desired state", "box"), ("pr", "<b>Pull request</b><br>approved by the owner", "box"),
         ("pol", "<b>Policies</b><br>labels, secrets, sidecar, schemas", "soft"), ("argo", "<b>Argo CD</b><br>aligns the cluster", "box"),
         ("cl", "<b>Cluster</b><br>namespace per domain and layer", "accent")]
for i, (k, label, kind) in enumerate(STEPS):
    d.box(k, label, 40 + i * 250, 70, 210, 60, kind)
    if i:
        d.edge(STEPS[i - 1][0], k)
d.box("ref", "Deployment refused<br>with the rule it breaks", 540, 180, 210, 56, "ext")
d.edge("pol", "ref", "refused", color=RED, dashed=True)
d.box("l", "<b>Five independent locks between the cluster and the ERP</b>", 40, 320, 800, 30, "text")
d.box("cx", "<b>cnx-erp</b>", 40, 400, 160, 60)
LOCKS = ["<b>1</b> Close outgoing traffic<br>network policy", "<b>2</b> Make the ERP invisible<br>visible to system-erp only",
         "<b>3</b> One named passage<br>egress gateway", "<b>4</b> Keep the locks in place<br>RBAC and policies",
         "<b>5</b> Close on the ERP side<br>firewall, one account"]
prev = "cx"
for i, label in enumerate(LOCKS):
    k = f"k{i}"
    d.box(k, label, 230 + i * 180, 394, 164, 72, "soft")
    d.edge(prev, k)
    prev = k
d.box("erp", "<b>ERP</b>", 1150, 392, 120, 76, "db")
d.edge(prev, "erp")
d.box("proof", "As proof, a scheduled test calls the ERP from another namespace and passes only if the call fails", 230, 500, 884, 50, "ext")
d.write()

# 40: reusing an access, and comparing the declared map with reality
d = Diagram("40-governance", "Governance through the access request circuit and the observed map", 1320, 580)
d.box("l1", "<b>Reusing an access</b>", 40, 50, 600, 30, "text")
REQ = [("q0", "Requesting team", "ext"), ("q1", "<b>Catalog</b><br>find the operation or topic", "box"),
       ("q2", "<b>Pull request</b><br>in the owner's repository", "box"), ("q3", "<b>Owner approves</b><br>security consulted if sensitive", "accent"),
       ("q4", "<b>Merge</b><br>deploys the access, updates the catalog", "box")]
for i, (k, label, kind) in enumerate(REQ):
    d.box(k, label, 40 + i * 250, 90, 210, 60, kind)
    if i:
        d.edge(REQ[i - 1][0], k)
d.box("l2", "<b>Declared map compared with reality</b>", 40, 240, 600, 30, "text")
d.box("dec", "<b>Declared map</b><br>catalog from Git and labels", 40, 290, 280, 70)
d.box("obs", "<b>Observed map</b><br>traces and the call graph of the mesh", 40, 430, 280, 70)
d.box("cmp", "<b>Comparison</b><br>continuous", 440, 360, 200, 70, "accent")
d.edge("dec", "cmp", via=[(320, 325), (380, 325), (380, 380), (440, 380)])
d.edge("obs", "cmp", via=[(320, 465), (380, 465), (380, 410), (440, 410)])
for i, label in enumerate(["<b>Observed, not declared</b><br>an anomaly to investigate", "<b>Declared, never observed</b><br>proposed for removal", "<b>No traffic for a quarter</b><br>access proposed for removal"]):
    y = 290 + i * 80
    d.box(f"o{i}", label, 760, y, 320, 60)
    d.edge("cmp", f"o{i}", via=[(640, 395), (700, 395), (700, y + 30), (760, y + 30)])
d.write()

# 41: how a change to the model is proposed and decided
d = Diagram("41-change-process", "A proposed change goes from a case to a decision", 1320, 470)
STEPS = [("c0", "<b>A real case</b><br>a chain, a cost, a derogation", "ext"), ("c1", "<b>Issue</b><br>names the page and the identifier", "box"),
         ("c2", "<b>Discussion</b><br>evidence, alternatives", "box"), ("c3", "<b>Pull request</b><br>refers to the issue", "box"),
         ("c4", "<b>Maintainers decide</b><br>merge or close, with the reason", "accent")]
for i, (k, label, kind) in enumerate(STEPS):
    d.box(k, label, 40 + i * 250, 80, 210, 64, kind)
    if i:
        d.edge(STEPS[i - 1][0], k)
d.box("small", "<b>Small correction</b><br>typo, link, clearer sentence, by pull request without issue", 290, 340, 460, 56)
d.edge("small", "c4", via=[(750, 368), (1290, 368), (1290, 112), (1250, 112)])
d.box("lvl", "<b>Level change or withdrawal</b><br>open for comments at least two weeks", 790, 230, 460, 56, "soft")
d.edge("c3", "lvl", via=[(895, 144), (895, 230)], color=BLUE, dashed=True, straight=True)
d.box("reg", "<b>Register of derogations</b><br>repeated derogations are evidence", 40, 230, 300, 56, "soft")
d.edge("reg", "c0", via=[(145, 230), (145, 144)], color=BLUE, dashed=True)
d.write()

# 42: how field notes feed the model
d = Diagram("42-field-note-loop", "From the field to the model", 1320, 400)
LOOP = [("n0", "<b>An integration chain</b><br>in production", "ext"), ("n1", "<b>Field note</b><br>what was tried, what happened", "accent"),
        ("n2", "<b>Pattern or case study</b><br>when the lesson generalizes", "box"), ("n3", "<b>Principle revised</b><br>when cases show its cost", "box")]
for i, (k, label, kind) in enumerate(LOOP):
    d.box(k, label, 40 + i * 320, 90, 260, 64, kind)
    if i:
        d.edge(LOOP[i - 1][0], k)
d.box("back", "<b>The model</b> · principles, patterns, case studies, reference implementation", 40, 270, 1220, 56, "soft")
d.edge("n3", "back", via=[(1130, 154), (1130, 270)], straight=True)
d.edge("back", "n0", "applied again", via=[(170, 270), (170, 154)], color=BLUE, dashed=True, straight=True)
d.write()

# RMIA_MAIN_ONLY=1 builds the diagrams of this file alone, without the sets.
if not os.environ.get("RMIA_MAIN_ONLY"):
    for script in sorted(Path(__file__).parent.joinpath("sets").glob("*.py")):
        runpy.run_path(str(script))
