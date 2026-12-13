"""Diagrams 220 to 289: the section diagrams of the pattern pages (context, sequence, variants, failures, related patterns)."""
import drawing
from drawing import BLUE, INK, RED, Diagram

drawing.KIND["life"] = "rounded=0;html=1;fillColor=#8d8d8d;strokeColor=none;"
drawing.KIND["bad"] = drawing.FONT + f"fillColor=#ffffff;strokeColor={RED};fontColor={INK};dashed=1;"

EDGE_OF_THE_SITE = drawing.EDGE
drawing.EDGE = drawing.EDGE.replace("fontSize=11", "fontSize=12")

STYLE = {"call": {}, "event": {"color": BLUE, "dashed": True}, "no": {"color": RED, "dashed": True}, "back": {"dashed": True}}


def seq(name, title, lanes, msgs, w=1000, step=46, note_w=230):
    """A sequence over time: one lane per component, messages from top to bottom."""
    n = len(lanes)
    sp = (w - 60) / n
    hw = int(min(sp - 20, 180))
    h = 150 + len(msgs) * step
    d = Diagram(name, title, w, h)
    at = {}
    for i, (key, label, kind) in enumerate(lanes):
        cx = int(30 + sp * i + sp / 2)
        at[key] = cx
        d.box(key + "_l", "", cx - 1, 104, 2, h - 124, "life")
        d.box(key, label, cx - hw // 2, 56, hw, 44, kind)
    for i, m in enumerate(msgs):
        y = 144 + i * step
        if m[0] == "note":
            kind = m[3] if len(m) > 3 else "box"
            x = min(max(at[m[1]] - note_w // 2, 10), w - note_w - 10)
            d.box(f"n{i}", m[2], x, y - 17, note_w, 34, kind)
        else:
            a, b, label = m[0], m[1], m[2]
            way = 1 if at[a] < at[b] else -1
            d.edge(a + "_l", b + "_l", label, via=[(at[a] + way, y), (at[b] - way, y)], straight=True,
                   **STYLE[m[3] if len(m) > 3 else "call"])
    d.write()


def columns(name, title, cols, w=1000, bh=58):
    """Variants side by side: a heading per column, then what changes, from top to bottom."""
    n = len(cols)
    cw = int((w - 40 - (n - 1) * 20) / n)
    rows = max(len(c[1]) for c in cols)
    d = Diagram(name, title, w, 140 + rows * (bh + 34))
    for i, (head, boxes) in enumerate(cols):
        x = 20 + i * (cw + 20)
        d.box(f"h{i}", f"<b>{head}</b>", x, 60, cw, 40, "soft")
        prev = f"h{i}"
        for j, label in enumerate(boxes):
            d.box(f"c{i}_{j}", label, x, 134 + j * (bh + 34), cw, bh)
            d.edge(prev, f"c{i}_{j}")
            prev = f"c{i}_{j}"
    d.write()


def decision(name, title, questions, final, w=880):
    """Questions from top to bottom; each sends to another pattern, the last answer keeps this one."""
    d = Diagram(name, title, w, 150 + len(questions) * 96)
    for i, (question, branch, outcome, onward) in enumerate(questions):
        y = 60 + i * 96
        d.box(f"q{i}", question, 30, y, 400, 56)
        d.box(f"o{i}", outcome, w - 330, y, 300, 56, "soft")
        d.edge(f"q{i}", f"o{i}", branch)
        if i:
            d.edge(f"q{i - 1}", f"q{i}", questions[i - 1][3])
    d.box("final", final, 30, 60 + len(questions) * 96, 400, 56, "accent")
    d.edge(f"q{len(questions) - 1}", "final", questions[-1][3])
    d.write()


def relmap(name, center, left, right, right_head="Known elsewhere as", w=980):
    """The pattern in the middle, the patterns of the site on the left, the names of the literature on the right."""
    rows = max(len(left), len(right))
    h = 120 + rows * 78
    d = Diagram(name, "How this pattern connects to the others", w, h)
    mid = 88 + (rows * 78 - 20) // 2
    d.box("lh", "<b>On this site</b>", 30, 52, 260, 26, "text")
    if right:
        d.box("rh", f"<b>{right_head}</b>", w - 290, 52, 260, 26, "text")
    d.box("c", center, w // 2 - 120, mid - 35, 240, 70, "accent")
    for i, label in enumerate(left):
        y = 88 + i * 78
        d.box(f"l{i}", label, 30, y, 260, 58)
        d.edge("c", f"l{i}", via=[(w // 2 - 120, mid), (w // 2 - 160, mid), (w // 2 - 160, y + 29), (290, y + 29)])
    for i, label in enumerate(right):
        y = 88 + i * 78
        d.box(f"r{i}", label, w - 290, y, 260, 58, "ext")
        d.edge("c", f"r{i}", via=[(w // 2 + 120, mid), (w // 2 + 160, mid), (w // 2 + 160, y + 29), (w - 290, y + 29)], dashed=True)
    d.write()


def hurt(name, title, sources, target, labels, w=880, target_kind="db"):
    """The situation before the pattern: what reaches the target without rules, in red."""
    n = len(sources)
    h = 90 + n * 74
    d = Diagram(name, title, w, h)
    top = 70 + (n * 74 - 18) // 2 - 45
    d.box("t", target, w - 220, top, 180, 90, target_kind)
    for i, label in enumerate(sources):
        y = 70 + i * 74
        d.box(f"s{i}", label, 30, y, 290, 56, "ext")
        yt = top + int(90 * (i + 1) / (n + 1))
        x = 450 + int(abs(i - (n - 1) / 2) * 26)
        d.edge(f"s{i}", "t", labels[i], via=[(320, y + 28), (x, y + 28), (x, yt), (w - 220, yt)], color=RED, dashed=True)
    d.write()


# ---------------------------------------------------------------- request through an entry (220-225)
hurt("220-request-context", "Without the pattern, every caller reaches the system its own way",
     ["<b>Web shop</b><br>retries three times", "<b>Call centre tool</b><br>no timeout", "<b>Mobile application</b><br>a peak no one planned"],
     "<b>ERP</b>", ["direct call", "direct call", "direct call"])

seq("221-request-sequence", "On a web order, timeouts decrease from the caller to the system",
    [("shop", "<b>Web shop</b>", "ext"), ("entry", "<b>web-api</b>", "box"), ("flow", "<b>sales-flow</b>", "accent"),
     ("cnx", "<b>cnx-erp</b>", "box"), ("erp", "<b>ERP</b>", "ext"), ("bus", "<b>Kafka</b> · topic<br>sales.order.created", "topic")],
    [("shop", "entry", "1 basket · 4 s"), ("entry", "flow", "order.create · 3 s"), ("flow", "cnx", "2 read stock · 2 s"),
     ("cnx", "erp", "3 call · 1.5 s"), ("flow", "cnx", "create order, with key"), ("cnx", "erp", "written once"),
     ("flow", "bus", "4 sales.order.created", "event"), ("flow", "entry", "answer", "back"), ("entry", "shop", "answer", "back")], w=1000)

d = Diagram("222-retries-at-one-level", "Retries at two levels multiply; at one level they are counted", 900, 340)
d.box("t1", "<b>Two levels</b>", 40, 50, 200, 24, "text")
d.box("m1", "<b>Mesh</b><br>3 attempts", 40, 80, 200, 56)
d.box("c1", "<b>cnx-erp</b><br>3 attempts", 340, 80, 200, 56)
d.box("e1", "<b>ERP</b>", 690, 68, 150, 80, "db")
d.edge("m1", "c1", "3 calls")
d.edge("c1", "e1", "up to 9 calls", color=RED, dashed=True)
d.box("t2", "<b>One level</b>", 40, 190, 200, 24, "text")
d.box("m2", "<b>Mesh</b><br>no retry", 40, 220, 200, 56)
d.box("c2", "<b>cnx-erp</b><br>the only level, with 1 retry", 340, 220, 200, 56, "accent")
d.box("e2", "<b>ERP</b>", 690, 208, 150, 80, "db")
d.edge("m2", "c2", "1 call")
d.edge("c2", "e2", "2 calls at most")
d.write()

seq("223-request-lost-answer", "After a lost answer to a write, the retry finds the key and writes nothing",
    [("caller", "<b>Caller</b>", "ext"), ("cnx", "<b>cnx-erp</b>", "accent"), ("erp", "<b>ERP</b>", "ext")],
    [("caller", "cnx", "create order, key = order number"), ("cnx", "erp", "write"), ("cnx", "caller", "answer lost", "no"),
     ("caller", "cnx", "retry, same key"), ("note", "cnx", "key known, no second write"), ("cnx", "caller", "the order that exists", "back")], w=820)

decision("224-request-when-not", "Is a synchronous request the right exchange?",
         [("Can the caller go on without the answer?", "yes", "<b>Publish an event</b>", "no"),
          ("Does the operation take longer than a few seconds?", "yes", "<b>Command and event pair</b>", "no"),
          ("Is the same data read again and again?", "yes", "<b>Reference data distributed by events</b>", "no"),
          ("Is the callee another business flow?", "yes", "<b>Events on a Kafka topic</b>", "no")],
         "<b>Synchronous request through an entry</b>")

relmap("225-request-related", "<b>Synchronous request through an entry</b>",
       ["<b>Reference data by events</b><br>when the same data is read repeatedly", "<b>Command and event pair</b><br>when the operation is long",
        "<b>Single access point</b><br>what keeps the system behind its connector"],
       ["<b>Request-Reply</b><br>Hohpe and Woolf", "<b>Correlation Identifier</b><br>Hohpe and Woolf",
        "<b>Idempotent Receiver</b><br>Hohpe and Woolf", "<b>Transactional Outbox</b><br>the event kept with the write"])

# ---------------------------------------------------------------- reference data by events (227-232)
hurt("227-reference-data-context", "Without the pattern, the load on the master grows with each consumer",
     ["<b>Web shop</b><br>a read at every page view", "<b>Reporting</b><br>a heavy query every night", "<b>Mobile application</b><br>a peak no one planned"],
     "<b>ERP</b><br>master of items", ["direct read", "direct read", "direct read"])

seq("228-reference-data-sequence", "One change of item 40231 reaches every copy, and no consumer calls the ERP",
    [("buyer", "<b>Buyer</b>", "ext"), ("erp", "<b>ERP</b>", "ext"), ("cnx", "<b>cnx-erp</b>", "accent"),
     ("bus", "<b>Kafka</b> · topic<br>erp.item.changed", "topic"), ("cat", "<b>catalog-flow</b>", "box"), ("log", "<b>logistics-flow</b>", "box")],
    [("buyer", "erp", "1 changes the item"), ("cnx", "erp", "2 detects, reads it all"), ("cnx", "bus", "item 40231, complete", "event"),
     ("bus", "cat", "3 replaces its copy", "event"), ("bus", "log", "4 updates size and weight", "event")], w=1000)

d = Diagram("229-complete-state-or-notification", "What the event carries decides what consumers must do", 960, 340)
ROWS = [("<b>Identifier only</b><br>item 40231 changed", "box", "Each consumer calls the master to know what changed, so the load returns", "bad", RED),
        ("<b>Changed fields only</b><br>the new price", "box", "Each consumer must hold the previous state; a lost event corrupts the copy", "bad", RED),
        ("<b>Complete state</b><br>the whole item", "accent", "Each event is enough on its own; a replay rebuilds a copy", "soft", BLUE)]
for i, (left, lk, right, rk, color) in enumerate(ROWS):
    y = 64 + i * 90
    d.box(f"a{i}", left, 40, y, 280, 60, lk)
    d.box(f"b{i}", right, 540, y, 380, 60, rk)
    d.edge(f"a{i}", f"b{i}", color=color, dashed=True)
d.write()

columns("230-reference-data-variants", "Three variants of the same stream",
        [("Shared read model", ["One flow keeps the copy and owns it", "Small consumers read it through its contract"]),
         ("Filtered stream", ["The producer publishes one stream for all", "Each consumer filters on receipt"]),
         ("Effective date", ["The event carries the date of the change", "A flow activates the change at that time"])], w=960)

seq("231-reference-data-outage", "A consumer that was down resumes from its last position",
    [("cnx", "<b>cnx-erp</b>", "box"), ("bus", "<b>Kafka</b> · topic<br>erp.item.changed", "topic"), ("rep", "<b>Reporting</b>", "accent")],
    [("cnx", "bus", "item A", "event"), ("bus", "rep", "read", "event"), ("note", "rep", "down for some hours", "bad"),
     ("cnx", "bus", "items B and C", "event"), ("note", "bus", "kept for the declared retention", "soft"),
     ("note", "rep", "back, resumes after item A"), ("bus", "rep", "items B and C, in order", "event")], w=820)

relmap("232-reference-data-related", "<b>Reference data distributed by events</b>",
       ["<b>Change capture at the connector</b><br>the producer side", "<b>Synchronous request</b><br>for a single read of the freshest value"],
       ["<b>Event-Carried State Transfer</b><br>Fowler, 2017", "<b>Event Notification</b><br>the approach it is opposed to"])

# ---------------------------------------------------------------- file ingestion by reference (234-239)
hurt("234-file-context", "Without the pattern, three ordinary accidents happen with no error for any of them",
     ["<b>A file still being written</b>", "<b>The same file dropped twice</b>", "<b>No file today</b>"],
     "<b>Batch processing</b>", ["a truncated batch", "records created twice", "nobody notices"], target_kind="box")

seq("235-file-sequence", "A file of 200 orders is stored once, published by reference and processed line by line",
    [("dist", "<b>Distributor</b>", "ext"), ("entry", "<b>edi-gateway</b>", "accent"), ("store", "<b>File storage</b>", "box"),
     ("bus", "<b>Kafka</b> · topic<br>edi.orders.received", "topic"), ("flow", "<b>sales-flow</b>", "box"), ("cnx", "<b>cnx-erp</b>", "box")],
    [("dist", "entry", "1 file, then its marker"), ("note", "entry", "2 the fingerprint is new"), ("entry", "store", "3 stores the file"),
     ("entry", "bus", "3 publishes the reference", "event"), ("bus", "flow", "4 reference", "event"),
     ("flow", "store", "reads the file as a stream"), ("flow", "cnx", "5 one order, one key"),
     ("note", "flow", "6 report published: 200, 199, 1")], w=1000)

seq("236-file-complete-marker", "A marker file tells the entry that the transfer is finished",
    [("dist", "<b>Sender</b>", "ext"), ("folder", "<b>Drop folder</b>", "box"), ("entry", "<b>edi-gateway</b>", "accent")],
    [("dist", "folder", "writes orders-0412.edi"), ("note", "entry", "a file without marker waits"),
     ("dist", "folder", "writes orders-0412.edi.done"), ("entry", "folder", "sees the marker, reads the file once")], w=820)

seq("237-file-duplicate", "The same file under another name is recognized by its fingerprint",
    [("dist", "<b>Distributor</b>", "ext"), ("entry", "<b>edi-gateway</b>", "accent"), ("bus", "<b>Kafka</b> · topic<br>edi.orders.received", "topic")],
    [("dist", "entry", "orders-0412-retry.edi"), ("note", "entry", "fingerprint already received"),
     ("note", "entry", "duplicate logged"), ("entry", "bus", "nothing published", "no")], w=820)

d = Diagram("238-file-partial-failure", "One wrong line is rejected with its reason; the batch goes on", 960, 320)
d.box("f", "<b>Stored file</b><br>200 orders", 40, 130, 170, 60, "ext")
d.box("s", "<b>sales-flow</b><br>one record at a time, one key each", 290, 130, 260, 60, "accent")
d.box("o1", "<b>199 orders created</b>", 670, 54, 250, 56)
d.box("o2", "<b>1 line rejected</b><br>with its reason, returned to the sender", 670, 132, 250, 56, "bad")
d.box("o3", "<b>Report</b><br>200 received, 199 created, 1 rejected", 670, 210, 250, 56, "soft")
d.edge("f", "s")
d.edge("s", "o1", via=[(550, 148), (610, 148), (610, 82), (670, 82)])
d.edge("s", "o2", via=[(550, 160), (670, 160)], color=RED, dashed=True, straight=True)
d.edge("s", "o3", via=[(550, 172), (610, 172), (610, 238), (670, 238)], color=BLUE, dashed=True)
d.write()

relmap("239-file-related", "<b>File ingestion by reference</b>",
       ["<b>A partner that sends and receives</b><br>files in the other direction", "<b>Command and event pair</b><br>a result also carried by reference",
        "<b>Scheduled run</b><br>the same single execution, for a timer"],
       ["<b>Claim Check</b><br>Hohpe and Woolf", "<b>Idempotent Receiver</b><br>Hohpe and Woolf", "<b>Splitter</b><br>Hohpe and Woolf"])

# ---------------------------------------------------------------- command and event pair (241-246)
seq("241-command-event-context", "Without the pattern, a long synchronous call is retried, and the operation starts twice",
    [("flow", "<b>billing-flow</b>", "box"), ("cnx", "<b>cnx-erp</b>", "box"), ("erp", "<b>ERP</b>", "ext")],
    [("flow", "cnx", "synchronous call"), ("cnx", "erp", "extraction starts"), ("note", "flow", "timeout, no answer yet", "bad"),
     ("flow", "cnx", "retry", "no"), ("cnx", "erp", "a second extraction starts", "no")], w=820)

seq("242-command-event-sequence", "The monthly extraction as a command, a wait, then an event with a reference",
    [("flow", "<b>billing-flow</b>", "accent"), ("req", "<b>Kafka</b> · topic<br>erp.extraction.requested", "topic"), ("ready", "<b>Kafka</b> · topic<br>erp.extraction.ready", "topic"),
     ("cnx", "<b>cnx-erp</b>", "box"), ("erp", "<b>ERP</b>", "ext"), ("store", "<b>File storage</b>", "box")],
    [("flow", "req", "1 the command", "event"), ("note", "flow", "wait recorded, deadline 06:00"),
     ("req", "cnx", "2 new identifier", "event"), ("cnx", "erp", "extraction of November"),
     ("cnx", "store", "3 file and fingerprint"), ("cnx", "ready", "the event", "event"),
     ("ready", "flow", "4 reference", "event"), ("note", "flow", "wait closed"), ("flow", "store", "reads the file as a stream")], w=1000)

columns("243-command-event-variants", "Four variants of the pair",
        [("Accepted, then ready", ["An entry answers \"accepted\" with the identifier", "The caller follows the status or is notified"]),
         ("Progress events", ["Intermediate events under the same identifier", "The deadline stays on completion"]),
         ("Result small enough", ["The event carries the result itself", "No storage is needed"]),
         ("Scheduled command", ["A scheduled run of the flow", "sends the command"])])

seq("244-command-event-no-answer", "When no event arrives, the deadline expires, the owner is alerted and the command is sent again",
    [("flow", "<b>billing-flow</b>", "accent"), ("req", "<b>Kafka</b> · topic<br>erp.extraction.requested", "topic"), ("cnx", "<b>cnx-erp</b>", "box"),
     ("owner", "<b>Owner of billing</b>", "ext")],
    [("flow", "req", "command, identifier X", "event"), ("req", "cnx", "delivered", "event"), ("note", "flow", "wait, deadline 06:00"),
     ("note", "cnx", "no event published", "bad"), ("note", "flow", "06:00, the wait has expired"), ("flow", "owner", "alert"),
     ("flow", "req", "same command, identifier X", "event")], w=900)

decision("245-command-event-when-not", "Is a command and event pair the right exchange?",
         [("Does the operation last a few seconds, for a caller that needs the answer?", "yes", "<b>Synchronous request</b>", "no"),
          ("Does the caller need to know when the operation finishes?", "no", "<b>A single event, with no wait</b>", "yes"),
          ("Is it the distribution of data that changes over time?", "yes", "<b>Reference data distributed by events</b>", "no")],
         "<b>Command and event pair</b>")

relmap("246-command-event-related", "<b>Command and event pair</b>",
       ["<b>Wait with an owner and a deadline</b><br>the wait on the side of the flow", "<b>Scheduled run</b><br>often what sends the command",
        "<b>Synchronous request</b><br>when the operation is short"],
       ["<b>Request-Reply</b><br>asynchronous form, Hohpe and Woolf", "<b>Correlation Identifier</b><br>Hohpe and Woolf",
        "<b>Claim Check</b><br>for the result, Hohpe and Woolf"])

# ---------------------------------------------------------------- scheduled run (248-253)
hurt("248-scheduled-context", "Without the pattern, a timer in the code runs once per instance",
     ["<b>Instance 1</b><br>timer in the code", "<b>Instance 2</b><br>the same timer", "<b>Instance 3</b><br>the same timer"],
     "<b>ERP</b>", ["02:00 run", "02:00 run", "02:00 run"])

seq("249-scheduled-sequence", "During the monthly close, one instance runs and another takes over after a failure",
    [("i1", "<b>billing-flow</b><br>instance 1", "accent"), ("i2", "<b>billing-flow</b><br>instance 2", "box"),
     ("cnx", "<b>cnx-erp</b>", "box"), ("bus", "<b>Kafka</b> · topic<br>billing.close.finished", "topic")],
    [("note", "i1", "02:00, holds the lease, starts"), ("note", "i2", "sees the lease, stands by"),
     ("i1", "cnx", "extraction, then invoices with keys"), ("note", "i1", "03:10, node failure", "bad"),
     ("note", "i2", "lease expired, takes over"), ("i2", "cnx", "resumes; known keys are skipped"),
     ("i2", "bus", "04:20 the close is finished", "event")], w=960)

columns("250-single-execution-mechanisms", "Four ways to guarantee one execution, each with its limit",
        [("Leader election by lease", ["Only the holder of the lease runs schedules", "The lease duration sets how fast another takes over"]),
         ("Single active consumer", ["The schedule produces a message; one consumer receives it", "The schedule itself must still run once"]),
         ("Scheduler without overlap", ["An external scheduler refuses a second job", "The component must expose an entry point"]),
         ("Lock in a database", ["The run takes a lock with an expiry", "The lock must expire if the holder dies"])])

seq("251-scheduled-absence", "A run that does not start is noticed from outside the component",
    [("flow", "<b>billing-flow</b>", "box"), ("watch", "<b>Absence watch</b>", "accent"), ("owner", "<b>Billing team</b>", "ext")],
    [("note", "flow", "02:00, nothing starts", "bad"), ("note", "watch", "02:15, no start seen"), ("watch", "owner", "alert: run not started"),
     ("note", "watch", "05:00, end of the window"), ("watch", "owner", "alert: run not finished")], w=820)

decision("252-scheduled-when-not", "Is a scheduled run of the business flow the right trigger?",
         [("Does the processing react to something that happens, a file or a change?", "yes", "<b>Trigger it on that event</b>", "no"),
          ("Is the schedule purely technical, such as a purge?", "yes", "<b>A platform job, still declared</b>", "no")],
         "<b>Scheduled run with a single execution</b>")

relmap("253-scheduled-related", "<b>Scheduled run with a single execution</b>",
       ["<b>Command and event pair</b><br>how the run often starts", "<b>File ingestion by reference</b><br>when a file is the trigger",
        "<b>Change capture at the connector</b><br>when a change is the trigger"],
       ["<b>Monthly billing close</b><br>case study", "<b>ERP prices with an effective date</b><br>case study"], right_head="Seen in")

# ---------------------------------------------------------------- change capture (255-260)
d = Diagram("255-change-capture-context", "Without the pattern, a change inside the system reaches no one", 900, 260)
d.box("buyer", "<b>Buyer</b>", 40, 100, 150, 56, "ext")
d.box("erp", "<b>ERP</b>", 300, 86, 150, 84, "db")
d.box("c1", "<b>catalog-flow</b><br>keeps the old price in its copy", 610, 60, 250, 56, "bad")
d.box("c2", "<b>pricing-flow</b><br>is not told", 610, 144, 250, 56, "bad")
d.edge("buyer", "erp", "enters a price")
d.edge("erp", "c1", "no call", via=[(450, 116), (530, 116), (530, 88), (610, 88)], color=RED, dashed=True)
d.edge("erp", "c2", "no event", via=[(450, 140), (530, 140), (530, 172), (610, 172)], color=RED, dashed=True)
d.write()

seq("256-change-capture-sequence", "At 10:02 a person changes item 4711, and the change is detected, checked and published once",
    [("buyer", "<b>Buyer</b>", "ext"), ("erp", "<b>ERP</b>", "ext"), ("cnx", "<b>cnx-erp</b>", "accent"),
     ("bus", "<b>Kafka</b> · topic<br>erp.item.changed", "topic"), ("cat", "<b>catalog-flow</b>", "box"), ("pri", "<b>pricing-flow</b>", "box")],
    [("buyer", "erp", "1 edits item 4711"), ("cnx", "erp", "2 reads the change"), ("note", "cnx", "3 not its own write, so passes"),
     ("note", "cnx", "4 reads the complete item"), ("cnx", "bus", "5 item 4711, complete", "event"),
     ("note", "cnx", "resume point moves"), ("bus", "cat", "6 updates its copy", "event"), ("bus", "pri", "6 updates its copy", "event")], w=1000)

seq("257-change-capture-own-write", "10:05, the connector sees its own write and does not publish it",
    [("flow", "<b>sales-flow</b>", "box"), ("cnx", "<b>cnx-erp</b>", "accent"), ("erp", "<b>ERP</b>", "ext"), ("bus", "<b>Kafka</b> · topic<br>erp.item.changed", "topic")],
    [("flow", "cnx", "create an order"), ("cnx", "erp", "write, with the chain identifier"), ("erp", "cnx", "the change reader sees that write", "back"),
     ("note", "cnx", "chain identifier found, dropped"), ("cnx", "bus", "nothing published", "no")], w=900)

columns("258-change-capture-variants", "Four ways to find the changes, each with its limit",
        [("Log-based capture", ["Reads the transaction log or a change table", "Sees every change, in order, deletions included",
                                "Needs access to the log and its retention"]),
         ("Polling with a resume point", ["Queries the rows modified since the resume point", "Works with any system that dates its changes",
                                         "Misses deletions and intermediate states"]),
         ("Notifications", ["The system calls the connector at each change", "No polling, close to real time",
                            "Notifications can be lost, so completeness is checked"]),
         ("Outbox written by the system", ["The event is written with the change", "Nothing is published that was not committed",
                                          "The code of the system must be modifiable"])], w=1000)

seq("259-change-capture-restart", "After a restart in the middle of a batch, changes are read again, published again and ignored by consumers",
    [("cnx", "<b>cnx-erp</b>", "accent"), ("bus", "<b>Kafka</b> · topic<br>erp.item.changed", "topic"), ("cons", "<b>catalog-flow</b>", "box")],
    [("cnx", "bus", "changes 1 to 3", "event"), ("bus", "cons", "applied", "event"), ("note", "cnx", "restart before the resume point is saved", "bad"),
     ("cnx", "bus", "changes 1 to 3, again", "event"), ("bus", "cons", "same complete state", "event"),
     ("note", "cons", "duplicates change nothing"), ("note", "cnx", "resume point saved after publication")], w=820, note_w=270)

relmap("260-change-capture-related", "<b>Change capture at the connector</b>",
       ["<b>Reference data by events</b><br>what consumers do with the events", "<b>Wait with an owner and a deadline</b><br>for a change with a date of effect",
        "<b>Synchronous request</b><br>when the value is needed at a precise moment", "<b>Scheduled run</b><br>for one bulk read a day"],
       ["<b>Change Data Capture</b><br>the general technique", "<b>Transactional Outbox</b><br>when the system can be modified",
        "<b>Channel Adapter</b><br>Hohpe and Woolf"])

# ---------------------------------------------------------------- wait with a deadline (262-267)
seq("262-wait-context", "Without the pattern, the wait lives in memory, and a missing answer is never noticed",
    [("flow", "<b>sales-flow</b>", "box"), ("cnx", "<b>cnx-distributor</b>", "box"), ("dist", "<b>Distributor</b>", "ext")],
    [("flow", "cnx", "order response"), ("cnx", "dist", "sent"), ("note", "flow", "waits, in memory"),
     ("note", "flow", "restart, the wait is gone", "bad"), ("note", "dist", "never acknowledges", "bad")], w=820)

seq("263-wait-sequence", "From 14:00 to 14:40, the wait is recorded first, then closed by the acknowledgment",
    [("flow", "<b>sales-flow</b>", "accent"), ("store", "<b>Persisted waits</b>", "soft"), ("cnx", "<b>cnx-distributor</b>", "box"),
     ("dist", "<b>Distributor</b>", "ext"), ("entry", "<b>edi-gateway</b>", "box")],
    [("flow", "store", "1 ack of 4711, deadline 16:00"), ("flow", "cnx", "response 4711"), ("cnx", "dist", "sent at 14:00"),
     ("dist", "entry", "2 acknowledgment, 14:40"), ("entry", "flow", "acknowledgment of response 4711", "event"),
     ("flow", "store", "3 wait closed")], w=1000)

seq("264-wait-expiry", "At 16:00, with no acknowledgment, the wait expires and its action runs",
    [("flow", "<b>sales-flow</b>", "accent"), ("store", "<b>Persisted waits</b>", "soft"), ("cnx", "<b>cnx-distributor</b>", "box"),
     ("admin", "<b>Sales administration</b>", "ext")],
    [("flow", "store", "4 finds a wait past its deadline"), ("flow", "store", "marks it expired"), ("flow", "admin", "alert"),
     ("flow", "cnx", "resend, with a new wait"), ("note", "flow", "5 16:20, late acknowledgment"), ("flow", "store", "recorded and reported")], w=960)

columns("265-wait-kinds", "Four kinds of wait, with what is awaited and what runs at expiry",
        [("Acknowledgment", ["A partner confirms receipt, within hours", "At expiry: alert, then resend"]),
         ("Date of effect", ["A date arrives, days or weeks ahead", "At expiry: the fact itself, apply the price"]),
         ("Result of a long operation", ["A completion event, minutes or hours later", "At expiry: alert, check the status"]),
         ("Answer from another domain", ["An event from another business flow", "At expiry: alert the owner, cancel or escalate"])])

d = Diagram("266-wait-states", "In the states of a wait, every way out is recorded", 940, 320)
d.box("open", "<b>Open</b><br>persisted, with a deadline", 50, 128, 200, 60, "accent")
d.box("closed", "<b>Closed</b><br>the process resumes", 400, 50, 210, 56)
d.box("expired", "<b>Expired</b><br>action runs, owner alerted", 400, 130, 210, 56)
d.box("cancelled", "<b>Cancelled</b><br>removed, with a trace", 400, 210, 210, 56)
d.box("late", "<b>Late fact</b><br>recorded and reported", 710, 130, 190, 56, "soft")
d.edge("open", "closed", "the fact arrives", via=[(250, 144), (320, 144), (320, 78), (400, 78)])
d.edge("open", "expired", "the deadline passes", via=[(250, 158), (400, 158)], straight=True)
d.edge("open", "cancelled", "the fact is cancelled", via=[(250, 172), (320, 172), (320, 238), (400, 238)])
d.edge("expired", "late", "it arrives after", color=BLUE, dashed=True)
d.write()

relmap("267-wait-related", "<b>Wait with an owner and a deadline</b>",
       ["<b>Command and event pair</b><br>the wait for a completion event", "<b>A partner that sends and receives</b><br>the wait for an acknowledgment",
        "<b>Change capture at the connector</b><br>a date of effect never depends on polling"],
       ["<b>Process Manager</b><br>Hohpe and Woolf", "<b>Correlation Identifier</b><br>Hohpe and Woolf"])

# ---------------------------------------------------------------- compensation (269-274)
d = Diagram("269-compensation-context", "Without the pattern, a process that fails halfway leaves effects behind", 920, 300)
d.box("s1", "<b>1 · Reserve stock</b><br>done", 40, 64, 230, 56)
d.box("s2", "<b>2 · Create order</b><br>done", 345, 64, 230, 56)
d.box("s3", "<b>3 · Take payment</b><br>fails", 650, 64, 230, 56, "bad")
d.box("l1", "Stock reserved for an order<br>that will not exist", 40, 200, 230, 56, "bad")
d.box("l2", "An order without<br>its payment", 345, 200, 230, 56, "bad")
d.edge("s1", "s2")
d.edge("s2", "s3")
d.edge("s1", "l1", "left behind", color=RED, dashed=True)
d.edge("s2", "l2", "left behind", color=RED, dashed=True)
d.write()

seq("270-compensation-sequence", "When the payment of a web order fails, the steps done are undone in reverse order",
    [("flow", "<b>sales-flow</b>", "accent"), ("wms", "<b>cnx-wms</b>", "box"), ("erp", "<b>cnx-erp</b>", "box"), ("pay", "<b>cnx-payment</b>", "box")],
    [("flow", "wms", "1 reserve: R-881"), ("flow", "erp", "2 create the order: 4711"), ("flow", "pay", "3 take the payment"),
     ("pay", "flow", "technical failure, after one retry", "no"), ("note", "flow", "4 failed, steps read in reverse"),
     ("flow", "erp", "5 cancel 4711"), ("flow", "wms", "6 release R-881"), ("note", "flow", "7 order refused, fact published")], w=960)

columns("271-compensation-variants", "Orchestrated inside a domain, choreographed between domains",
        [("Orchestrated", ["One business flow calls each step", "It keeps the list of the steps done", "Compensation lives in that flow, in one place"]),
         ("Choreographed", ["Each domain reacts to the events of the others", "A \"failed\" event triggers the compensation",
                            "Compensation lives in each domain"])], w=820)

seq("272-compensation-fails", "A compensation that fails is kept, with an alert, until someone replays it",
    [("flow", "<b>sales-flow</b>", "accent"), ("wms", "<b>cnx-wms</b>", "box"), ("queue", "<b>Error queue</b><br>of sales-flow", "soft"),
     ("owner", "<b>Owner</b>", "ext")],
    [("flow", "wms", "release R-881"), ("wms", "flow", "error", "no"), ("flow", "queue", "release R-881, kept"),
     ("queue", "owner", "alert"), ("owner", "queue", "replays the release"), ("note", "wms", "stock released")], w=960)

d = Diagram("273-compensation-lost-answer", "After a timeout on a payment, the step may have happened", 960, 300)
d.box("t", "<b>Timeout on the payment</b><br>taken or not is unknown", 40, 112, 230, 64, "bad")
d.box("a", "<b>Status check</b><br>ask the provider before deciding", 370, 50, 270, 60)
d.box("b", "<b>Refund request</b><br>accepted even when no payment exists", 370, 178, 270, 60)
d.box("c", "<b>A choice of design</b><br>made in the business flow", 740, 112, 190, 64, "soft")
d.edge("t", "a", via=[(270, 132), (320, 132), (320, 80), (370, 80)])
d.edge("t", "b", via=[(270, 156), (320, 156), (320, 208), (370, 208)])
d.edge("a", "c", via=[(640, 80), (690, 80), (690, 132), (740, 132)], color=BLUE, dashed=True)
d.edge("b", "c", via=[(640, 208), (690, 208), (690, 156), (740, 156)], color=BLUE, dashed=True)
d.write()

relmap("274-compensation-related", "<b>Compensation across the steps of a process</b>",
       ["<b>Synchronous request</b><br>each step is one, with its idempotency key", "<b>Wait with an owner and a deadline</b><br>for a step whose answer comes later"],
       ["<b>Saga</b><br>Garcia-Molina and Salem, 1987", "<b>Process Manager</b><br>the orchestrated variant, Hohpe and Woolf"])

# ---------------------------------------------------------------- partner in and out (276-281)
d = Diagram("276-partner-context", "Without the pattern, one component mixes two directions and two sets of credentials", 960, 230)
d.box("dist", "<b>Distributor</b>", 40, 90, 170, 60, "ext")
d.box("comp", "<b>One partner component</b><br>reads and writes,<br>holds both accounts", 430, 78, 260, 84, "bad")
d.box("flow", "<b>sales-flow</b>", 790, 90, 130, 60)
d.edge("dist", "comp", "orders, acknowledgments", via=[(210, 104), (430, 104)], straight=True)
d.edge("comp", "dist", "responses", via=[(430, 138), (210, 138)], straight=True)
d.edge("comp", "flow", both=True)
d.write()

seq("277-partner-sequence", "In an EDI exchange, the entry only reads and the connector only writes",
    [("dist", "<b>Distributor</b>", "ext"), ("entry", "<b>edi-gateway</b>", "accent"), ("flow", "<b>sales-flow</b>", "box"),
     ("erp", "<b>cnx-erp</b>", "box"), ("cnxd", "<b>cnx-distributor</b>", "accent")],
    [("dist", "entry", "1 ORDERS file"), ("entry", "flow", "order received", "event"), ("flow", "erp", "2 creates each order"),
     ("note", "flow", "4 wait for the acknowledgment, 2 h"), ("flow", "cnxd", "3 response", "event"),
     ("cnxd", "dist", "ORDRSP, with the write account"), ("dist", "entry", "5 acknowledgment file"),
     ("entry", "flow", "acknowledgment, wait closed", "event")], w=1000)

d = Diagram("278-partner-credentials", "With two components and two accounts, neither can act in the other direction", 960, 310)
d.box("srv", "<b>Server of the distributor</b>", 40, 115, 200, 70, "ext")
d.box("entry", "<b>edi-gateway</b><br>reads, never writes", 390, 50, 220, 60, "accent")
d.box("cnx", "<b>cnx-distributor</b><br>writes, never reads", 390, 190, 220, 60, "accent")
d.box("sr", "<b>Read account</b><br>readable by edi-gateway only", 710, 50, 220, 60, "soft")
d.box("sw", "<b>Write account</b><br>readable by cnx-distributor only", 710, 190, 220, 60, "soft")
d.edge("srv", "entry", "orders, acknowledgments", via=[(240, 135), (315, 135), (315, 80), (390, 80)])
d.edge("cnx", "srv", "responses", via=[(390, 220), (315, 220), (315, 165), (240, 165)])
d.edge("sr", "entry", color=BLUE, dashed=True)
d.edge("sw", "cnx", color=BLUE, dashed=True)
d.write()

columns("279-partner-variants", "Four situations, the same two roles",
        [("The partner calls an API", ["The entry is exposed through the gateway", "It has its own channel and quotas"]),
         ("The organization calls the partner", ["The connector calls the API of the partner", "It respects its quotas and delivery windows"]),
         ("A standard format, several partners", ["One entry and one connector", "One profile per partner"]),
         ("A specific format", ["Its own entry or connector", "or its own translation in a shared one"])])

seq("280-partner-absence", "A partner that stops sending produces no error, and the absence alert says so",
    [("dist", "<b>Distributor</b>", "ext"), ("entry", "<b>edi-gateway</b>", "box"), ("watch", "<b>Absence watch</b>", "accent"),
     ("owner", "<b>Business owner</b>", "ext")],
    [("note", "dist", "sends no file today", "bad"), ("note", "entry", "nothing to read, no error"),
     ("note", "watch", "the window ends with no file seen"), ("watch", "owner", "alert")], w=960)

relmap("281-partner-related", "<b>A partner that sends and receives</b>",
       ["<b>File ingestion by reference</b><br>what the entry does with a file", "<b>Wait with an owner and a deadline</b><br>the acknowledgment of a response"],
       ["<b>Channel Adapter</b><br>one per direction, Hohpe and Woolf", "<b>Anti-Corruption Layer</b><br>Evans, Domain-Driven Design"])

# ---------------------------------------------------------------- single access (283-288)
hurt("283-single-access-context", "Without the pattern, a core system attracts direct accesses",
     ["<b>Campaign tool</b><br>a database read, no quota", "<b>Extraction tool</b><br>its own credentials",
      "<b>Old point-to-point link</b><br>no contract", "<b>Script of an incident</b><br>never removed, no owner"],
     "<b>ERP</b>", ["", "", "", ""])

d = Diagram("284-single-access-locks", "Had one of the five independent locks failed, the next still holds", 1000, 250)
d.box("tool", "<b>Campaign tool</b><br>its read of the ERP is refused", 30, 84, 140, 76, "ext")
LOCKS = ["<b>1</b><br>Outgoing traffic closed", "<b>2</b><br>System not visible", "<b>3</b><br>Single named path out",
         "<b>4</b><br>Locks protected from change", "<b>5</b><br>System itself closed"]
for i, label in enumerate(LOCKS):
    d.box(f"k{i}", label, 200 + i * 130, 84, 106, 76)
    if i:
        d.edge(f"k{i - 1}", f"k{i}", dashed=True)
d.box("erp", "<b>ERP</b>", 850, 80, 110, 84, "db")
d.edge("tool", "k0", color=RED, dashed=True)
d.edge("k4", "erp", dashed=True)
d.box("cap", "Each lock has its own owner (platform team, network and security, security, owner of the system).", 200, 186, 760, 30, "text")
d.write()

columns("285-single-access-variants", "Where the locks sit, by kind of system",
        [("Hosted by a vendor", ["The locks on the system side are the vendor's", "Integration account, allow-list, quotas per client"]),
         ("Inside the same cluster", ["Network policies and service identities", "The system's own access control is the last lock"]),
         ("Read-only replica", ["The replica is a second system", "Its own connector or a data platform, its own owner"]),
         ("Very old system", ["The locks around it carry the whole protection", "The proof test is the only evidence"])])

seq("286-single-access-proof", "The proof test passes when its call fails, and alerts when a lock has gone",
    [("test", "<b>Proof test</b><br>every hour", "accent"), ("locks", "<b>Locks</b>", "box"), ("erp", "<b>ERP</b>", "ext"), ("owner", "<b>Owner of the test</b>", "ext")],
    [("test", "locks", "tries to call the ERP"), ("locks", "test", "refused, so the test passes", "back"),
     ("note", "locks", "a lock is removed by mistake", "bad"), ("test", "erp", "the call succeeds", "no"), ("test", "owner", "alert: the proof failed")], w=960)

seq("287-single-access-request", "The need behind a refused access is served by an existing stream",
    [("team", "<b>Campaign team</b>", "ext"), ("auth", "<b>Design authority</b>", "box"), ("sec", "<b>Security team</b>", "box"),
     ("bus", "<b>Kafka</b> · topic<br>erp.customer.changed", "topic")],
    [("team", "auth", "asks for customer data"), ("auth", "sec", "consulted on personal data"), ("auth", "team", "use the existing stream", "back"),
     ("bus", "team", "consumed into a local copy", "event")], w=960)

relmap("288-single-access-related", "<b>Single access point to a core system</b>",
       ["<b>Synchronous request</b><br>the path a call follows to the system", "<b>Reference data by events</b><br>reads served without any access",
        "<b>Change capture at the connector</b><br>changes leave by the same door"],
       ["<b>Defence in depth</b><br>independent layers of protection", "<b>Messaging Gateway</b><br>Hohpe and Woolf",
        "<b>Anti-Corruption Layer</b><br>Evans, Domain-Driven Design"])

drawing.EDGE = EDGE_OF_THE_SITE
