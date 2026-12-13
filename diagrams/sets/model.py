from drawing import BLUE, INK, RED, Diagram

# 05: the states of a contract version, from the proposal to the retirement
d = Diagram("05-contract-lifecycle", "In the life of a contract, compatible changes happen in place and breaking changes side by side", 1320, 500)
d.box("prop", "<b>Proposed</b><br>declared by its owner", 40, 80, 200, 64)
d.box("val", "<b>Validated</b><br>automatic checks, design authority when needed", 290, 80, 200, 64)
d.box("v1", "<b>Published · v1</b><br>any approved consumer", 540, 80, 220, 64, "accent")
d.box("v2", "<b>Published · v2</b><br>new consumers start here", 1060, 80, 220, 64)
d.box("minor", "<b>Compatible change</b><br>v1.1, v1.2, replaced in place", 540, 220, 220, 56, "soft")
d.box("dep", "<b>Deprecated · v1</b><br>served beside v2, use measured per consumer", 1000, 330, 280, 64, "soft")
d.box("ret", "<b>Retired · v1</b><br>no longer served, number never reused", 540, 330, 220, 64)
d.box("tests", "Contract tests written by each consumer run at every change of the provider, so a change that breaks one is breaking by definition.", 40, 430, 1240, 40, "text")
d.edge("prop", "val")
d.edge("val", "v1")
d.edge("v1", "v2", "breaking change, new major version")
d.edge("v1", "minor", via=[(610, 144), (610, 220)], straight=True)
d.edge("minor", "v1", via=[(690, 220), (690, 144)], straight=True)
d.edge("v2", "dep", "v1 deprecated, end announced", via=[(1170, 144), (1170, 330)], straight=True, color=BLUE, dashed=True)
d.edge("dep", "ret", "use at zero, or announced date", via=[(1000, 362), (760, 362)], straight=True)
d.write()

# 07: one typical change touches one component
d = Diagram("07-component-boundaries", "In a correct division, each typical change touches one component", 1320, 560)
d.box("partner", "<b>Distributor</b><br>sends EDI orders", 40, 250, 190, 64, "ext")
d.box("entry", "<b>edi-gateway</b><br>one emitter and its format", 310, 250, 190, 64)
d.box("flow", "<b>edi-sales-flow</b><br>one process of a domain", 580, 250, 190, 64)
d.box("cnx", "<b>cnx-erp-sales</b><br>one domain of a large system", 850, 250, 190, 64)
d.box("erp", "<b>ERP</b>", 1120, 242, 160, 80, "db")
d.box("c1", "<b>A partner changes its format</b>", 310, 90, 190, 56, "soft")
d.box("c2", "<b>A business rule changes</b>", 580, 90, 190, 56, "soft")
d.box("c3", "<b>The ERP is upgraded</b>", 850, 90, 190, 56, "soft")
d.broker("bus", 580, 400, 460, 90, [("t1", "sales.order.created")])
d.box("new", "<b>A new consumer</b><br>subscribes; nothing else changes", 1120, 423, 180, 64)
d.edge("partner", "entry")
d.edge("entry", "flow", "Order")
d.edge("flow", "cnx", "calls")
d.edge("cnx", "erp")
for c, x in (("c1", 405), ("c2", 675), ("c3", 945)):
    d.edge(c, {"c1": "entry", "c2": "flow", "c3": "cnx"}[c], "changes only this", via=[(x, 146), (x, 250)], straight=True, color=BLUE, dashed=True)
d.edge("flow", "t1", "publishes", via=[(750, 314), (750, 430)], straight=True, color=BLUE, dashed=True)
d.edge("t1", "new", "subscribes", via=[(1024, 455), (1120, 455)], straight=True, color=BLUE, dashed=True)
d.write()

# 08: a synchronous dependency goes down, data can go up through a Kafka topic
d = Diagram("08-dependencies-and-data", "Direction of dependencies and direction of data", 1100, 420)
d.broker("bus", 40, 60, 220, 314, [("t1", "erp.item.changed", 10, 200)])
d.box("flow", "<b>catalog-flow</b><br>keeps a local copy of items", 400, 80, 240, 64)
d.box("cnx", "<b>cnx-erp</b><br>publishes the changes of the ERP", 400, 300, 240, 64, "accent")
d.box("erp", "<b>ERP</b>", 800, 292, 160, 80, "db")
d.box("note", "Remove the subscriber and the connector does not change. The event creates no dependency from the connector to the flow, even though the data goes up.", 700, 80, 360, 90, "text")
d.edge("flow", "cnx", "calls, a synchronous dependency", via=[(520, 144), (520, 300)], straight=True)
d.edge("cnx", "erp", "reads, writes")
d.edge("cnx", "t1", "publishes", via=[(400, 332), (250, 332)], straight=True, color=BLUE, dashed=True)
d.edge("t1", "flow", "subscribes", via=[(250, 112), (400, 112)], straight=True, color=BLUE, dashed=True)
d.write()

# 09: the review of a chain before production, and the observed map after it
d = Diagram("09-conformance-review", "A chain is reviewed by tools first, by judgment second and against reality after", 1320, 480)
STEPS = [("decl", "<b>Declared chain</b><br>components, contracts, triggers, accesses", "box"),
         ("auto", "<b>Automatic checks</b><br>direction of calls, one translator, one producer, absence alerts", "box"),
         ("rev", "<b>Review</b><br>the questions that need judgment", "box"),
         ("prod", "<b>Production</b>", "accent"),
         ("obs", "<b>Observed map</b><br>compared with the declared map", "box")]
for i, (k, label, kind) in enumerate(STEPS):
    d.box(k, label, 40 + i * 260, 90, 220, 64, kind)
    if i:
        d.edge(STEPS[i - 1][0], k)
d.box("reg", "<b>Register of derogations</b><br>a must answered no, approved and dated", 820, 230, 260, 56, "soft")
d.edge("rev", "reg", via=[(620, 154), (620, 258), (820, 258)], color=BLUE, dashed=True)
d.edge("reg", "prod", via=[(930, 230), (930, 154)], straight=True, color=BLUE, dashed=True)
d.edge("rev", "decl", "nonconformity corrected, then declared again", via=[(580, 154), (580, 360), (180, 360), (180, 154)], color=RED, dashed=True)
d.edge("obs", "decl", "undeclared exchange is an anomaly · declared, never observed is a candidate for retirement",
       via=[(1170, 154), (1170, 430), (110, 430), (110, 154)], color=BLUE, dashed=True)
d.write()
