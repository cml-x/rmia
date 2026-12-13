"""Diagrams 10 to 14: the first five integration patterns."""
from drawing import BLUE, INK, RED, Diagram

# 10: a synchronous request through an entry, a flow and a connector
d = Diagram("10-request-through-an-entry", "A synchronous request with one direction, decreasing timeouts and one level of retries", 1320, 540)
ROW = [("caller", "<b>Caller</b><br>web shop", 40, 170, "ext"), ("entry", "<b>web-api</b><br>entry", 290, 200, "box"),
       ("flow", "<b>sales-flow</b><br>business flow", 570, 200, "accent"), ("cnx", "<b>cnx-erp</b><br>connector", 850, 200, "box")]
for k, label, x, w, kind in ROW:
    d.box(k, label, x, 110, w, 64, kind)
d.box("erp", "<b>ERP</b>", 1130, 102, 150, 80, "db")
d.edge("caller", "entry", "timeout 4 s")
d.edge("entry", "flow", "3 s")
d.edge("flow", "cnx", "2 s")
d.edge("cnx", "erp", "1.5 s")
d.edge("entry", "cnx", "never", via=[(390, 110), (390, 72), (950, 72), (950, 110)], color=RED, dashed=True)
NOTES = [("n1", "Validates, sets the correlation identifier, rejects invalid input with the reason", 290),
         ("n2", "Applies the rule of the process, calls the connectors it needs", 570),
         ("n3", "Quota per caller, the only retries, idempotency key on writes, cache with a lifetime", 850)]
for k, label, x in NOTES:
    d.box(k, label, x, 196, 180 if k == "n2" else 200, 90, "text")
d.broker("kafka", 570, 400, 440, 116, [])
d.box("bus", "topic <b>sales.order.created</b>", 10, 50, 420, 50, "topic", "kafka")
d.box("log", "<b>logistics-flow</b><br>business flow", 1090, 300, 190, 64)
d.edge("flow", "bus", "publishes after the write", via=[(758, 174), (758, 450)], color=BLUE, dashed=True, straight=True)
d.edge("bus", "log", "consumes at its own pace", via=[(1000, 475), (1185, 475), (1185, 364)], color=BLUE, dashed=True)
d.write()

# 11: reference data distributed as complete events, with local copies and reconciliation
d = Diagram("11-reference-data-by-events", "Reference data from one producer, as complete events, with a local copy per consumer", 1320, 600)
d.box("erp", "<b>ERP</b><br>master of items", 40, 270, 140, 80, "db")
d.box("cnx", "<b>cnx-erp</b><br>detects each change", 230, 278, 190, 64, "accent")
d.broker("kafka", 470, 210, 240, 190, [])
d.box("topic", "topic <b>erp.item.changed</b><br>complete item<br>key = item code<br>compacted", 10, 46, 220, 124, "topic", "kafka")
d.edge("erp", "cnx", "change")
d.edge("cnx", "topic", "publishes", color=BLUE, dashed=True)
CONSUMERS = [("c1", "<b>catalog-flow</b><br>web shop", 150), ("c2", "<b>logistics-flow</b><br>warehouse", 280), ("c3", "<b>Reporting</b>", 410)]
for i, (k, label, y) in enumerate(CONSUMERS):
    d.box(k, label, 800, y, 200, 64)
    d.box(f"copy{i}", "Local copy", 1080, y - 4, 150, 72, "db")
    d.edge("topic", k, via=[(740, 310), (740, y + 32)], color=BLUE, dashed=True)
    d.edge(k, f"copy{i}", "keeps")
d.box("rec", "<b>Reconciliation</b><br>nightly, alert above a threshold", 480, 60, 220, 56, "box")
d.edge("rec", "erp", "compares", via=[(110, 88)], color=BLUE, dashed=True)
d.edge("rec", "copy0", via=[(1155, 88)], color=BLUE, dashed=True)
d.edge("c3", "erp", "no direct read", via=[(900, 474), (900, 540), (110, 540), (110, 350)], color=RED, dashed=True)
d.write()

# 12: a file detected complete, deduplicated, stored, and processed by reference
d = Diagram("12-file-ingestion-by-reference", "A file ingested complete, once, by reference and line by line", 1320, 560)
d.box("partner", "<b>Distributor</b><br>drops EDI files", 40, 110, 160, 64, "ext")
d.box("folder", "<b>Drop folder</b><br>marker file when complete", 260, 110, 180, 64)
d.box("entry", "<b>edi-gateway</b><br>fingerprint, store, publish", 500, 110, 200, 64, "accent")
d.broker("kafka", 760, 64, 320, 136, [])
d.box("bus", "topic <b>edi.orders.received</b><br>reference + fingerprint", 10, 50, 300, 70, "topic", "kafka")
d.box("store", "<b>File storage</b>", 540, 255, 160, 80, "db")
d.box("dup", "Same fingerprint, ignored and logged", 260, 266, 180, 56, "ext")
d.box("flow", "<b>sales-flow</b><br>reads as a stream, splits into orders", 780, 263, 280, 64)
d.box("cnx", "<b>cnx-erp</b>", 1120, 263, 160, 64)
d.box("rej", "<b>Rejected lines</b><br>each with its reason", 780, 420, 200, 64)
d.box("rep", "<b>Batch report</b><br>received, processed, rejected", 1020, 420, 260, 64)
d.box("watch", "<b>Absence watch</b><br>no file before 10:00 on a working day alerts the business owner", 40, 420, 400, 64, "soft")
d.edge("partner", "folder", "drops")
d.edge("folder", "entry", "reads once")
d.edge("entry", "bus", "publishes", color=BLUE, dashed=True)
d.edge("entry", "store", "stores", via=[(620, 174), (620, 255)], straight=True)
d.edge("entry", "dup", via=[(515, 174), (515, 294), (440, 294)])
d.edge("bus", "flow", "triggers", color=BLUE, dashed=True)
d.edge("flow", "store", "reads")
d.edge("flow", "cnx", "per order,<br>idempotency key")
d.edge("flow", "rej", via=[(880, 327), (880, 420)], straight=True)
d.edge("flow", "rep", via=[(1040, 327), (1040, 420)], straight=True)
d.write()

# 13: a command, a long operation in the connector, and an event carrying the reference
d = Diagram("13-command-event-pair", "A command and an event, with no synchronous call that lasts minutes", 1320, 600)
d.box("flow", "<b>billing-flow</b>", 40, 200, 200, 80, "accent")
d.box("wait", "<b>Persisted wait</b><br>deadline 06:00, then alert and planned action", 40, 70, 300, 56, "soft")
d.broker("kafka", 400, 130, 260, 236, [])
d.box("req", "topic <b>erp.extraction.requested</b>", 10, 50, 240, 45, "topic", "kafka")
d.box("ready", "topic <b>erp.extraction.ready</b>", 10, 115, 240, 45, "topic", "kafka")
d.box("corr", "correlation identifier on both", 10, 172, 240, 50, "text", "kafka")
d.box("cnx", "<b>cnx-erp</b>", 800, 200, 200, 80)
d.box("erp", "<b>ERP</b>", 1120, 200, 160, 80, "db")
d.box("store", "<b>File storage</b><br>result + fingerprint", 800, 440, 200, 80, "db")
d.edge("flow", "req", "1 · requested", via=[(240, 210), (410, 210)], color=BLUE, dashed=True)
d.edge("req", "cnx", via=[(650, 210), (800, 210)], color=BLUE, dashed=True)
d.edge("cnx", "erp", "2 · extracts, minutes")
d.edge("cnx", "store", "stores", via=[(900, 280), (900, 440)], straight=True)
d.edge("cnx", "ready", "3 · ready", via=[(800, 265), (650, 265)], color=BLUE, dashed=True)
d.edge("ready", "flow", via=[(410, 265), (240, 265)], color=BLUE, dashed=True)
d.edge("flow", "store", "4 · reads by reference", via=[(140, 280), (140, 480), (800, 480)])
d.edge("flow", "wait", "keeps", via=[(140, 200), (140, 126)], straight=True)
d.write()

# 14: a declared schedule, one execution among several instances, an absence watch
d = Diagram("14-scheduled-run", "A scheduled run that is declared, executed once and watched for absence", 1240, 480)
d.box("sched", "<b>Declared schedule</b><br>0 2 1 * * · company time zone<br>window 02:00 to 05:00<br>owner: billing", 40, 112, 240, 100, "soft")
d.box("app", "billing-flow · 3 instances", 340, 90, 300, 330, "layer")
d.box("i1", "<b>Instance 1</b><br>holds the lease, runs", 20, 40, 260, 64, "accent", parent="app")
d.box("i2", "<b>Instance 2</b><br>standby", 20, 140, 260, 64, "ext", parent="app")
d.box("i3", "<b>Instance 3</b><br>standby", 20, 240, 260, 64, "ext", parent="app")
d.box("cnx", "<b>cnx-erp</b><br>rate set by the ERP owner", 720, 130, 200, 64)
d.box("erp", "<b>ERP</b><br>window reserved", 1000, 122, 180, 80, "db")
d.box("watch", "<b>Absence watch</b><br>not started by 02:15 or not finished by 05:00 alerts the owner", 720, 320, 460, 64, "soft")
d.edge("sched", "i1", "triggers")
d.edge("i1", "cnx", "idempotent calls")
d.edge("cnx", "erp")
d.edge("watch", "app", "watches", color=BLUE, dashed=True)
d.write()
