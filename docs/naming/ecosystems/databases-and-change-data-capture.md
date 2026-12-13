---
title: "Naming Database Access and Change Data Capture"
sidebar_label: "Databases and CDC"
sidebar_position: 8
description: "Database users, schemas, CDC topics, replication slots and outbox tables named after the connector that owns them, with the rule for engines that refuse hyphens."
keywords: ["naming conventions", "integration naming", "Kafka topic naming", "Apache Camel route naming", "integration catalog", "integration architecture"]
image: /img/previews/naming.png
---

Databases are where naming conventions meet the oldest constraints of the estate, with identifiers that refuse hyphens, fold case, or stop at 30 characters on an old Oracle and at 8 on a mainframe security system. They are also where the model is most often bypassed. A report that reads the ERP's tables directly and a flow that writes into a staging table "just this once" are each a second access to a system, which [A3](/principles/a-separation-of-responsibilities) forbids. Names help here, because every object a connector creates in a database can say which connector owns it, and anything that does not is a finding.

![Everything a connector creates in a database carries the connector's name](/img/diagrams/580-db-overview.drawio.png)

| Element | Pattern | Example (illustrative) |
|---|---|---|
| Connector reading a database | `cnx-<system>-<object set>`; capture is a mechanism, never part of the name | `cnx-orion-stock` |
| Database user or role | The connector name, hyphens replaced by underscores | `cnx_orion_stock` |
| Schema for the connector's own tables | The same | `cnx_orion_stock` |
| Raw change topics (private) | `<connector>.cdc.<schema>.<table>` | `cnx-orion-stock.cdc.erp.mara` |
| Published topic | `<system>.<object>.<event>` | `erp.item.changed` |
| Replication slot, publication | The connector name in the database's syntax | `cnx_orion_stock` |
| Outbox table | `outbox`, in the owning component's schema | `sales_flow.outbox` |

## Only a connector touches the database

The rule is the model's, and naming makes it checkable. A database account belongs to one connector and is named after it. An audit of the database's users then reads as a list of components, with `cnx_orion_stock`, `cnx_orion_sales`, and the accounts of the system's own application. Any other account (a BI tool, a flow, a person's login used by a script) is a second access point, and the name alone shows it.

Read-only replicas change nothing to the rule. A connector that reads a replica to spare the primary is still the connector of that system, with the same name and the same user on the replica; the replica is an endpoint in its configuration.

![A database audit by user name shows connectors, the application, and the accounts that should not be there](/img/diagrams/581-db-access-audit.drawio.png)

## When the database refuses the name

The canonical name is the one in the catalog, `cnx-orion-stock`. When an engine refuses it, the name is translated by fixed rules, the same for every connector, so that the translation can be computed and never needs to be remembered.

1. **Hyphens become underscores.** Unquoted identifiers in PostgreSQL, Oracle, SQL Server and Db2 do not accept `-`; `cnx_orion_stock` is unambiguous because the canonical names never contain underscores.
2. **Case follows the engine.** PostgreSQL folds unquoted identifiers to lower case, Oracle and Db2 to upper case; `CNX_ORION_STOCK` on Oracle is the same name. Quoting identifiers to preserve a case nobody else uses only creates names that must be typed with quotes forever.
3. **Length limits use a registered short form.** PostgreSQL stops at 63 bytes and Oracle before 12.2 at 30, which canonical names rarely reach. A mainframe security system (RACF user IDs, at most 8 characters) is another matter. There the catalog records a short form for the connector, `CXERPSTK` for instance, and that mapping is the only place it is defined.

A translated name is an alias of the canonical one, declared in the catalog with the connector ([N6](/naming/naming-rules#n6--a-name-leads-to-its-owner)). Nobody invents a database user name by hand.

![The canonical name, and its forms in each engine](/img/diagrams/582-db-identifier-rules.drawio.png)

## The connector's own schema

A connector sometimes needs tables of its own in the system's database, such as a resume point for polling, a staging table for a batch load the system imports, or an outbox. They go in a schema named after the connector (`cnx_orion_stock`), never in the application's schema among its business tables. The owner of the database sees at once which tables belong to integration and to whom, and dropping a retired connector removes one schema.

Inside that schema, plain names such as `resume_point`, `stg_item` and `outbox` are enough because the schema already says who owns them.

![The connector's tables live in its own schema, apart from the application's tables](/img/diagrams/583-db-connector-schema.drawio.png)

## Change data capture

Log-based capture (Debezium and similar tools) is one of the variants of [change capture at the connector](/patterns/change-capture-at-the-connector). It is how a connector finds changes, so the component keeps the name of the connector it belongs to, `cnx-orion-stock`, and never `erp-cdc` or `debezium-erp`. A separate component named after the tool would be a second access to the ERP, with its own owner and no translation.

Capture produces raw change records, one per table, in the system's vocabulary (table `MARA`, column `MATNR`). Those records are internal to the connector. They go to private topics named after the connector, `cnx-orion-stock.cdc.<schema>.<table>`, with write and read access granted to the connector alone. Debezium builds its topic names as `<topic prefix>.<schema>.<table>`, so setting the prefix to `cnx-orion-stock.cdc` gives exactly that form. The connector then joins, filters and translates these records, and publishes complete facts on the system's public topic, `erp.item.changed`.

Why keep raw topics private and named after the connector? A consumer that subscribes to `cnx-orion-stock.cdc.erp.mara` has read the ERP's tables by another route, and the ERP team cannot change a column without breaking it. The name says who owns the topic; the ACL makes sure nobody else reads it.

![Raw change records stay in private topics of the connector; the published topic carries the translated fact](/img/diagrams/584-db-cdc-topics.drawio.png)

## Replication slots and publications

Log-based capture leaves objects in the database, namely a replication slot and a publication in PostgreSQL, a capture process or a change table elsewhere. Tool defaults (`debezium`, `dbz_publication`) say nothing about who owns them, and a forgotten slot keeps the database's log from being cleaned until the disk fills up. Name them after the connector in the database's syntax, `cnx_orion_stock`, so that the database team can find the owner of a slot that has stopped advancing.

![A slot named after its connector can be traced when it stops advancing](/img/diagrams/585-db-slots.drawio.png)

## Outbox tables

When a component writes its events in its own database in the same transaction as the change (the outbox variant), the table is called `outbox` and lives in the component's schema, which gives `sales_flow.outbox` for the sales flow and `cnx_orion_stock.outbox` if a connector needs one. One table per component keeps the relay simple and the ownership clear.

The relay that reads the outbox publishes to the topic the event belongs to, under the published name (`sales.order.created`). Debezium's outbox event router would by default route to `outbox.event.<aggregate type>`; configure the route so that the published name is used, because a topic named after a table would leak the mechanism into every consumer.

![The outbox is a table of the component; the event leaves under its published name](/img/diagrams/586-db-outbox.drawio.png)

## Regional and subsidiary databases

A database per country is a system per country when the data differs. `erp-fr` and `erp-de` give `cnx-vega-stock` and `cnx-helios-stock`, users `cnx_vega_stock` and `cnx_helios_stock`, published topics `erp-fr.item.changed` and `erp-de.item.changed` ([countries, entities and regional clusters](/naming/ecosystems/kafka-topics-and-consumer-groups#countries-entities-and-regional-clusters)). A single database with a column for the company code is one system, and the company code travels in the published event.

On a mainframe Db2 shared by several subsidiaries, short forms may run out quickly within 8 characters. Reserve a position for the entity (`CXFRSTK`, `CXDESTK`) in the registered short forms of the catalog, rather than numbering them `CX0001`, which nobody can read.

![One database per country gives one connector per country; a shared database keeps one connector](/img/diagrams/587-db-regional.drawio.png)

## Names that point to a problem

| Name seen | What it suggests | What to do |
|---|---|---|
| A database user `bi_reader` or `etl` | A second access to the system, outside any connector | Bring the need behind a connector, or record a dated derogation |
| `debezium-erp`, `erp-cdc` as a component | The capture tool became a component of its own | Capture belongs to the connector, `cnx-orion-stock` |
| A consumer group on `cnx-orion-stock.cdc.*` that is not the connector | Someone reads the system's tables through Kafka | Close the ACL; consume `erp.item.changed` |
| Replication slot `debezium` | Nobody will know whose slot is filling the disk | Rename after the connector |
| Topic `outbox.event.order` | The outbox mechanism is visible to consumers | Route to `sales.order.created` |
| Tables `INT_TMP_01` in the application schema | Integration tables mixed with business tables | A schema per connector |

## See also

- [Change capture at the connector](/patterns/change-capture-at-the-connector)
- [Single access to a core system](/patterns/single-access-to-a-core-system)
- [Naming rules for integration components](/naming/naming-rules)
- [Naming Kafka topics, consumer groups and schemas](/naming/ecosystems/kafka-topics-and-consumer-groups)
- [Kafka event bus](/reference-implementation/event-bus)
