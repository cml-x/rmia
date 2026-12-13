---
title: "Naming SAP Integration Artifacts"
sidebar_label: "SAP"
sidebar_position: 6
description: "How IDocs, BAPIs, RFC destinations, OData services and SAP organizational units stay inside connectors, while names outside speak the published language."
keywords: ["naming conventions", "integration naming", "Kafka topic naming", "Apache Camel route naming", "integration catalog", "integration architecture"]
image: /img/previews/naming.png
---

SAP brings more names of its own than any other system of an estate. Message types and basic types of IDocs (`MATMAS05`, `DEBMAS07`, `ORDERS05`), function modules (`BAPI_CUSTOMER_GETDETAIL2`), logical systems and RFC destinations, partner profiles, OData services and CDS views, plus a hierarchy of organizational units from the company code down to the plant. Each of them is precise and well known to SAP specialists. None of them belongs in the name of a flow or a topic, where people who never open SAP will read it.

For the model, SAP is a system like the others. It sits behind its connectors, which translate its vocabulary into the published language ([A1](/principles/a-separation-of-responsibilities), [A3](/principles/a-separation-of-responsibilities)). Naming follows from that boundary. Inside a connector, SAP's names are kept as SAP specialists know them; outside, they are replaced by the words of the domains.

![SAP's own names stay inside the connector; outside, only the published language](/img/diagrams/550-sap-inside-the-connector.drawio.png)

| SAP artifact | Where its name lives | What the estate sees instead |
|---|---|---|
| IDoc message type and basic type | Connector configuration | An event topic or an operation, `erp.item.changed` or `order.create` |
| BAPI or RFC function module | Connector code | An operation of the contract, `customer.read` |
| OData service, CDS view | Connector configuration | An operation or an event of the published language |
| Logical system, partner profile, port | SAP and the connector configuration | The connector name, recorded in the catalog |
| RFC destination | SAP and the connector configuration | Derived from the connector name |
| Company code, sales organization, plant | Fields of the messages | Never a segment of a name, for a global instance |

## In names, SAP is neither "SAP" nor "ERP"

An SAP system has a name in the organization before it has one in the integration estate. Suppose the group calls its S/4HANA instance Orion in its application portfolio. Its connectors are `cnx-orion-sales`, `cnx-orion-finance`, `cnx-orion-stock`, because the application code names everything bound to the instance, the connectors, their RFC destinations, their technical users. Its topics are `erp.item.changed`, `erp.customer.changed`. The role code names what other components consume, because a consumer wants the item master of the ERP, whichever instance holds it ([N2](/naming/naming-rules#n2--the-scope-is-a-domain-a-system-or-a-channel)). The SAP system ID (`S4P`) and the client stay in the connector's configuration; they identify the instance for the Basis team, not for the estate.

Resisting the temptation deserves an explanation, because it is strong. An estate that names its connector `cnx-sap-sales` and its topics `sap.item.changed` writes the vendor into every access right, every consumer group, every alert and every contract. What the model saves when the ERP changes is shown by the [ERP replacement](/case-studies/erp-replacement) case, where the connectors are rewritten under the application code of the new instance while the flows and topics stay. With `sap` in the names, the same replacement also renames every topic and every subscription, which is precisely the cost the case study avoids.

Releases raise the same problem, more quietly. `s4` or `ecc` in a name looks harmless until the migration from ECC to S/4HANA, the most common SAP project of this decade, turns `cnx-ecc-sales` into a rename across the estate. When two SAP instances run side by side during such a migration, they are two systems of the estate with two application codes, the ones the portfolio gives them (`orion` for the S/4HANA target, `vela` for the ECC being retired), never their release. The topics keep `erp`, so consumers move from one producer to the other without changing subscription.

Where a product name has already crept in, rename it with an alias period ([N4](/naming/naming-rules#n4--a-name-lives-as-long-as-the-component)) at the next contract version, rather than in a dedicated project; the catalog records the old name until the last consumer has moved.

![The application code names the instance, the role code what consumers read; the product names neither](/img/diagrams/551-sap-system-code.drawio.png)

## IDocs map to events and operations

An outbound IDoc is SAP announcing that something changed; in the estate it becomes an event of the published language, published by the connector that owns the object set. `MATMAS` becomes `erp.item.changed`, `DEBMAS` becomes `erp.customer.changed`, `INVOIC` becomes `erp.invoice.issued`. Each object keeps the domain's word, `item` rather than SAP's material, `customer` rather than debtor.

An inbound IDoc is SAP's way of receiving a request. On the connector's contract, `ORDERS` arriving in SAP is the operation `order.create`, called by `sales-flow`; the flow never knows that an IDoc of basic type `ORDERS05` is built behind it. Basic type, version, segment layout and extension belong to the configuration of the connector, recorded in its catalog entry, so that the SAP team can move from `ORDERS05` to a newer type without touching a flow.

![IDoc message types map to events and operations of the published language](/img/diagrams/552-sap-idoc-mapping.drawio.png)

## BAPIs, RFCs and OData services stay behind operations

A synchronous read of a customer may call `BAPI_CUSTOMER_GETDETAIL2`, an OData service of the customer master, or a custom function module written by the SAP team. In every case `cnx-orion-sales` exposes `customer.read` on its contract, through the route `cnx.orion.customer.read`. When the SAP team replaces a BAPI by an OData service, which S/4HANA migrations do all the time, the operation keeps its name and its consumers see nothing.

Custom development on the SAP side has its own naming, in the customer namespace (`Z` or `Y` prefixes, or a registered `/ABC/` namespace). That naming is the SAP team's business. Each operation's custom objects are listed in the connector's catalog entry, so that an SAP upgrade can find them.

## Logical systems, partner profiles and RFC destinations

Some names live on both sides, because SAP needs to know who it talks to. Those objects follow SAP's own constraints, which are stricter than the platform's (capitals, ten characters for a logical system, no hyphens in many fields), so they cannot carry the connector name as is. They are derived from it and recorded in the catalog.

- The logical system of SAP itself keeps the SAP convention of system ID and client (`PRDCLNT100` in many landscapes), owned by the SAP basis team.
- The logical system or partner number that represents the integration platform is derived from the connector (`CNXORISAL` for `cnx-orion-sales`, within ten characters), one per connector, so that a partner profile always points to one owner ([N6](/naming/naming-rules#n6--a-name-leads-to-its-owner)).
- The RFC destination and the port carry the connector name in SAP's case (`CNX_ORION_SALES`).

One partner profile shared by every connector is a common shortcut. It saves an afternoon of configuration and costs, later, the ability to tell which connector sent a failed IDoc.

![SAP configuration objects keep SAP's naming and live in the connector's configuration](/img/diagrams/553-sap-configuration.drawio.png)

## Company codes, sales organizations and plants

A group that runs one global SAP instance has one system, Orion, and the countries exist inside it as organizational units, a company code per legal entity and the sales organizations and plants below it. Those are data. For every country the order event is `erp.order.changed`; the company code goes into the key (so that ordering holds per company) and into a header (so that consumers can filter without parsing the body). A topic `erp.order.changed.1000` per company code would multiply topics, access rights and schemas by the number of companies, and the next reorganization of company codes would rename them.

A group with one SAP instance per country has several systems, and the [generic examples](/naming/entries-flows-and-connectors#countries-subsidiaries-and-business-lines) apply. There are two application codes, `vega` and `helios`, hence `cnx-vega-sales` and `cnx-helios-sales`, and topics `erp-fr.invoice.issued` and `erp-de.invoice.issued`. Here again, the test is [N2](/naming/naming-rules#n2--the-scope-is-a-domain-a-system-or-a-channel): is the system different, or only the data in it?

Between the two sits the regional template, common in large groups, with one SAP instance per region built from a global template, each with its own application code (`orion` for EMEA, `lyra` for APAC). Each regional instance is a system of the estate, with its own connectors (`cnx-orion-sales`, `cnx-lyra-sales`), but the published language is the group's, so `erp-emea.item.changed` and `erp-apac.item.changed` share one schema. Consumers that do not care about the region subscribe to both through the catalog, not through a renamed topic.

![Company codes, sales organizations and plants travel as data, never as names](/img/diagrams/554-sap-org-units.drawio.png)

## Extraction and change capture

Changes that SAP does not announce by IDoc are captured, through a CDS view read on a schedule, an ODP extractor or a log-based capture tool. Capture runs as a route of the connector that owns the object set, `cnx.orion.item.capture` in `cnx-orion-stock`, and it publishes under the same topic as any other source of that fact (`erp.item.changed`). The extractor's name, the CDS view (`I_PRODUCT` or a custom view) and the delta mechanism are recorded in the catalog entry of the connector. A consumer that has to know whether an event came from an IDoc or from a CDS view is a consumer that will break when the SAP team changes the mechanism.

![An extraction from SAP publishes under the published language, whatever the extractor](/img/diagrams/555-sap-change-capture.drawio.png)

## Chain codes and SAP monitoring

SAP specialists follow an IDoc by its number and status (in transactions such as WE02 and BD87). Integration specialists follow a chain by its code and its chain identifier. Bridging the two is the connector's job. It writes the chain identifier into a field the SAP team can see (a reference field of the IDoc control record, or an extension segment) and logs the IDoc number next to the chain identifier. An incident on chain `SAL-012` can then be followed into SAP without asking anyone to search by timestamp.

## Names that point to a problem

| Name seen | What it suggests | What to check |
|---|---|---|
| `cnx-sap-sales`, `sap.item.changed` | The vendor in place of the application code and the role code | `cnx-orion-sales`; rename the topic to `erp.item.changed` at the next contract version |
| `cnx-s4-finance` | A release in the name | The application code of the instance, as in `cnx-orion-finance` |
| `erp.matmas.changed` | SAP's message type leaked into a topic | The domain's word for the object (`item`) |
| `cnx.orion.bapi_customer_getdetail2` | A function module as operation name | The operation of the contract, `customer.read` |
| `erp.order.changed.1000` | A company code in a topic name | The company code in the key and a header |
| One partner profile for every connector | Unclear ownership of inbound IDocs | One derived partner per connector |

## See also

- [Naming entries, business flows and connectors](/naming/entries-flows-and-connectors)
- [Naming Kafka topics, consumer groups and schemas](/naming/ecosystems/kafka-topics-and-consumer-groups)
- [ERP replacement](/case-studies/erp-replacement)
- [Single access to a core system](/patterns/single-access-to-a-core-system)
- [Change capture at the connector](/patterns/change-capture-at-the-connector)
