"""Diagrams 570 to 599: naming in the SaaS and database ecosystems."""
import drawing
from drawing import BLUE, INK, RED, Diagram

drawing.KIND.setdefault("no", drawing.FONT + f"fillColor=#ffffff;strokeColor={RED};fontColor={INK};dashed=1;")
drawing.KIND.setdefault("cap", drawing.FONT + f"fillColor=none;strokeColor=none;fontColor={INK};align=center;verticalAlign=top;")


def grid(d, prefix, rows, x, y, widths, h, kinds=None):
    """A table drawn as boxes: the first row is the header."""
    for r, cells in enumerate(rows):
        cx = x
        for c, label in enumerate(cells):
            kind = "soft" if r == 0 else (kinds[r - 1][c] if kinds else "box")
            d.box(f"{prefix}{r}-{c}", label, cx, y + r * h, widths[c], h, kind)
            cx += widths[c]


# 570: a SaaS application behind its connector
d = Diagram("570-saas-overview", "Every name created on the vendor side repeats the connector name", 1000, 420)
d.box("saas", "<b>CRM tenant</b> (vendor side)", 40, 70, 380, 320, "layer")
d.box("user", "integration user<br><b>cnx-crm-sales@…</b>", 70, 110, 320, 60, "box")
d.box("app", "connected app / OAuth client<br><b>cnx-crm-sales</b>", 70, 190, 320, 60, "box")
d.box("hook", "outbound notification<br><b>cnx-crm-sales account</b>", 70, 270, 320, 60, "box")
d.box("cnx", "<b>cnx-crm-sales</b>", 480, 190, 200, 60, "accent")
d.broker("k", 740, 160, 230, 120, [("t", "crm.account.changed")])
d.edge("app", "cnx", "calls")
d.edge("hook", "cnx", "pushes", via=[(430, 300), (580, 300), (580, 250)])
d.edge("cnx", "t", "publishes", color=BLUE)
d.write()

# 571: role code for topics, application code for connectors, vendor in the catalog
d = Diagram("571-saas-role-not-vendor", "The role code names the topics, the application code the connectors; the vendor stays in the catalog", 1000, 330)
grid(d, "g", [
    ["<b>Role code, in topics</b>", "<b>Application code</b>", "<b>Connector</b>", "<b>Vendor (catalog only)</b>"],
    ["crm · crm.account.changed", "nova", "cnx-nova-sales", "Salesforce"],
    ["itsm · itsm.incident.updated", "none, so the role code", "cnx-itsm", "ServiceNow"],
    ["hr · hr.worker.hired", "none, so the role code", "cnx-hr-workers", "Workday"],
], 40, 70, [280, 200, 210, 230], 54,
    kinds=[["accent", "box", "box", "ext"]] * 3)
d.write()

# 572: tenants
d = Diagram("572-saas-tenants", "Two distinct orgs are two systems; one global org with divisions is one system", 1000, 400)
d.box("l", "<b>Two orgs, two data models</b>", 40, 60, 440, 300, "layer")
d.box("o1", "org EMEA = system <b>crm-emea</b>", 70, 110, 380, 50, "ext")
d.box("c1", "<b>cnx-crm-emea-sales</b>", 70, 180, 380, 50, "accent")
d.box("o2", "org Americas = system <b>crm-amer</b>", 70, 240, 380, 50, "ext")
d.box("c2", "<b>cnx-crm-amer-sales</b>", 70, 300, 380, 46, "accent")
d.box("r", "<b>One global org, a division per country</b>", 520, 60, 440, 300, "layer")
d.box("o3", "one org = system <b>crm</b>", 550, 110, 380, 50, "ext")
d.box("c3", "<b>cnx-crm-sales</b>", 550, 180, 380, 50, "accent")
d.box("n3", "the country travels in the data<br>(division, record type)", 550, 250, 380, 60, "text")
d.write()

# 573: one identity per connector
d = Diagram("573-saas-identities", "One identity per connector on the vendor side", 1000, 380)
d.box("good", "<b>One identity each</b>", 40, 60, 440, 280, "layer")
for i, n in enumerate(["cnx-crm-sales", "cnx-crm-service", "cnx-crm-marketing"]):
    d.box(f"g{i}", f"user <b>{n}@…</b>", 70, 110 + i * 70, 380, 50, "box")
d.box("bad", "<b>One shared user</b>", 520, 60, 440, 280, "layer")
d.box("b0", "user <b>integration@…</b><br>used by three connectors", 550, 110, 380, 70, "no")
d.box("b1", "audit trail cannot tell which connector wrote; one secret opens all three", 550, 210, 380, 70, "text")
d.write()

# 574: notifications
d = Diagram("574-saas-notifications", "A vendor notification is received by the connector and published under the system's name", 1000, 320)
d.box("v", "vendor event<br><b>AccountChangeEvent</b>", 40, 110, 220, 70, "ext")
d.box("c", "<b>cnx-crm-sales</b><br>checks, translates", 340, 110, 220, 70, "accent")
d.broker("k", 640, 80, 320, 130, [("t", "crm.account.changed")])
d.edge("v", "c", "webhook")
d.edge("c", "t", "publishes", color=BLUE)
d.box("n", "The vendor's event name stays inside the connector", 40, 250, 920, 40, "cap")
d.write()

# 575: custom fields
d = Diagram("575-saas-custom-fields", "External IDs name their source; fields written by integration carry a prefix", 1000, 330)
grid(d, "g", [
    ["<b>Field on the CRM account</b>", "<b>Says</b>", "<b>Owner</b>"],
    ["Erp_Customer_Id__c (external ID)", "the ERP customer number, key of upserts", "cnx-crm-sales"],
    ["Int_Last_Sync__c", "written by integration, do not edit", "cnx-crm-sales"],
    ["Sync_Field_2__c", "nothing", "unknown"],
], 40, 70, [360, 380, 180], 56,
    kinds=[["accent", "box", "box"], ["box", "box", "box"], ["no", "no", "no"]])
d.write()

# 576: environments
d = Diagram("576-saas-environments", "The same connector name in every environment; the tenant changes with the configuration", 1000, 330)
for i, (env, tenant) in enumerate([("test", "sandbox"), ("acceptance", "full sandbox"), ("production", "production org")]):
    d.box(f"e{i}", f"<b>{env}</b><br>cnx-crm-sales", 40 + i * 320, 80, 260, 70, "accent" if i == 2 else "box")
    d.box(f"t{i}", tenant, 40 + i * 320, 210, 260, 60, "ext")
    d.edge(f"e{i}", f"t{i}", "configuration")
d.write()

# 577: quotas
d = Diagram("577-saas-quotas", "The tenant's API budget, split by connector", 1000, 320)
d.box("b", "<b>API requests per org, rolling 24 hours</b>", 40, 70, 920, 50, "layer")
for i, (n, w) in enumerate([("cnx-crm-sales", 420), ("cnx-crm-service", 300), ("cnx-crm-marketing", 200)]):
    x = 40 + sum([420, 300, 200][:i])
    d.box(f"s{i}", f"<b>{n}</b><br>its share, its alert", x, 140, w, 70, "accent" if i == 0 else "soft")
d.box("n", "With one shared user, the day the limit is reached nobody knows which chain consumed it", 40, 240, 920, 40, "cap")
d.write()

# 578: regional tenants
d = Diagram("578-saas-regional", "Regional tenants are distinct systems; the group view is a flow's own fact", 1200, 440)
d.box("eu", "org EU = <b>crm-eu</b>", 40, 80, 220, 56, "ext")
d.box("us", "org US = <b>crm-us</b>", 40, 270, 220, 56, "ext")
d.box("ceu", "<b>cnx-crm-eu-sales</b>", 290, 80, 210, 56, "accent")
d.box("cus", "<b>cnx-crm-us-sales</b>", 290, 270, 210, 56, "accent")
d.broker("keu", 530, 60, 310, 100, [("teu", "crm-eu.account.changed")], label="Kafka cluster EU")
d.broker("kus", 530, 250, 310, 100, [("tus", "crm-us.account.changed")], label="Kafka cluster US")
d.box("g", "group flow<br>publishes<br><b>customer.account.consolidated</b>", 880, 160, 300, 100, "box")
d.edge("eu", "ceu")
d.edge("us", "cus")
d.edge("ceu", "teu", color=BLUE)
d.edge("cus", "tus", color=BLUE)
d.edge("teu", "g", via=[(1030, 110), (1030, 160)], dashed=True, color=BLUE)
d.edge("tus", "g", via=[(1030, 300), (1030, 260)], dashed=True, color=BLUE)
d.box("n", "where residency rules allow it", 880, 380, 300, 40, "cap")
d.write()

# 580: database overview
d = Diagram("580-db-overview", "Everything a connector creates in a database carries the connector's name", 1000, 430)
d.box("db", "<b>Orion database</b>", 40, 70, 440, 330, "layer")
d.box("u", "user <b>cnx_orion_stock</b>", 70, 110, 380, 50, "box")
d.box("s", "schema <b>cnx_orion_stock</b><br>resume_point · stg_item · outbox", 70, 180, 380, 70, "box")
d.box("sl", "replication slot <b>cnx_orion_stock</b>", 70, 270, 380, 50, "box")
d.box("app", "application tables (MARA, …)", 70, 340, 380, 44, "ext")
d.box("c", "<b>cnx-orion-stock</b>", 530, 190, 190, 60, "accent")
d.broker("k", 760, 150, 220, 140, [("t", "erp.item.changed")])
d.edge("sl", "c", "reads changes", via=[(500, 295), (600, 295), (600, 250)])
d.edge("c", "t", "publishes", color=BLUE)
d.write()

# 581: access audit
d = Diagram("581-db-access-audit", "A database audit by user name shows connectors, the application, and accounts that should not be there", 1000, 360)
grid(d, "g", [
    ["<b>Database user</b>", "<b>Is</b>", "<b>Finding</b>"],
    ["cnx_orion_stock", "connector cnx-orion-stock", "expected"],
    ["cnx_orion_sales", "connector cnx-orion-sales", "expected"],
    ["erp_app", "the ERP application itself", "expected"],
    ["bi_reader", "a reporting tool", "second access point (A3)"],
], 40, 70, [260, 340, 320], 52,
    kinds=[["box"] * 3, ["box"] * 3, ["box"] * 3, ["no"] * 3])
d.write()

# 582: identifier rules
d = Diagram("582-db-identifier-rules", "The canonical name, and its form in each engine", 1000, 380)
d.box("canon", "catalog <b>cnx-orion-stock</b>", 360, 60, 280, 56, "accent")
grid(d, "g", [
    ["<b>Engine</b>", "<b>Form</b>", "<b>Rule applied</b>"],
    ["PostgreSQL", "cnx_orion_stock", "hyphen to underscore, lower case"],
    ["Oracle, Db2", "CNX_ORION_STOCK", "hyphen to underscore, upper case"],
    ["RACF user ID (8 characters)", "CXERPSTK", "short form registered in the catalog"],
], 40, 150, [300, 260, 360], 52,
    kinds=[["box", "soft", "box"]] * 3)
d.write()

# 583: connector schema
d = Diagram("583-db-connector-schema", "The connector's tables live in its own schema, apart from the application's tables", 1000, 330)
d.box("a", "<b>schema erp</b> (application)<br>MARA · MARC · VBAK …", 40, 80, 420, 160, "ext")
d.box("c", "<b>schema cnx_orion_stock</b><br>resume_point<br>stg_item<br>outbox", 540, 80, 420, 160, "soft")
d.box("n", "Retiring the connector drops one schema", 540, 260, 420, 40, "cap")
d.write()

# 584: CDC topics
d = Diagram("584-db-cdc-topics", "Raw change records stay in private topics of the connector; the published topic carries the fact", 1300, 460)
d.box("db", "<b>Orion database</b><br>tables MARA, MARC", 40, 170, 180, 80, "ext")
d.box("cdc", "log capture<br>inside <b>cnx-orion-stock</b>", 260, 170, 180, 80, "box")
d.box("k1", "<b>private</b> · cnx-orion-stock only", 480, 70, 360, 320, "broker")
d.box("r1", "topic <b>cnx-orion-stock.cdc.erp.mara</b>", 500, 130, 320, 70, "topic", parent="1")
d.box("r2", "topic <b>cnx-orion-stock.cdc.erp.marc</b>", 500, 240, 320, 70, "topic", parent="1")
d.box("tr", "<b>cnx-orion-stock</b><br>joins, translates", 880, 170, 170, 80, "accent")
d.broker("k2", 1080, 150, 200, 140, [("t", "erp.item.changed")], label="public")
d.edge("db", "cdc")
d.edge("cdc", "r1", via=[(460, 190), (460, 165)])
d.edge("cdc", "r2", via=[(460, 230), (460, 275)])
d.edge("r1", "tr", via=[(860, 165), (860, 190)])
d.edge("r2", "tr", via=[(860, 275), (860, 230)])
d.edge("tr", "t", color=BLUE)
d.box("no", "another consumer here reads the ERP's tables by another route", 480, 400, 360, 50, "no")
d.write()

# 585: slots
d = Diagram("585-db-slots", "A slot named after its connector can be traced when it stops advancing", 1000, 320)
d.box("a", "slot <b>debezium</b><br>log retained: growing", 40, 80, 400, 80, "no")
d.box("an", "whose is it? nobody knows", 40, 180, 400, 40, "cap")
d.box("b", "slot <b>cnx_orion_stock</b><br>log retained: growing", 560, 80, 400, 80, "soft")
d.box("bn", "the catalog gives the owner of cnx-orion-stock", 560, 180, 400, 40, "cap")
d.write()

# 586: outbox
d = Diagram("586-db-outbox", "The outbox is a table of the component; the event leaves under its published name", 1000, 320)
d.box("f", "<b>sales-flow</b>", 40, 80, 180, 60, "accent")
d.box("tb", "table <b>sales_flow.outbox</b><br>same transaction as the order", 280, 70, 260, 80, "box")
d.box("r", "relay", 600, 80, 120, 60, "box")
d.broker("k", 770, 50, 200, 130, [("t", "sales.order.created")])
d.edge("f", "tb", "writes")
d.edge("tb", "r")
d.edge("r", "t", color=BLUE)
d.box("no", "never topic <b>outbox.event.order</b> (the router's default)", 560, 220, 410, 56, "no")
d.write()

# 587: regional databases
d = Diagram("587-db-regional", "One database per country gives one connector per country; a shared database keeps one connector", 1000, 400)
d.box("l", "<b>A database per country</b>", 40, 60, 440, 300, "layer")
d.box("fr", "Vega, ERP France · user <b>cnx_vega_stock</b>", 70, 110, 380, 50, "ext")
d.box("frc", "<b>cnx-vega-stock</b> → erp-fr.item.changed", 70, 170, 380, 50, "accent")
d.box("de", "Helios, ERP Germany · user <b>cnx_helios_stock</b>", 70, 240, 380, 50, "ext")
d.box("dec", "<b>cnx-helios-stock</b> → erp-de.item.changed", 70, 300, 380, 46, "accent")
d.box("r", "<b>One database, a company code column</b>", 520, 60, 440, 300, "layer")
d.box("one", "erp · user <b>cnx_orion_stock</b>", 550, 110, 380, 50, "ext")
d.box("onec", "<b>cnx-orion-stock</b> → erp.item.changed", 550, 170, 380, 50, "accent")
d.box("onen", "the company code travels in the event", 550, 240, 380, 50, "text")
d.write()
