---
title: Shared Item Master
sidebar_position: 6
description: "Moving the web shop, warehouse and reporting from direct ERP reads to one stream of complete item events, with a local copy per consumer."
keywords: ["integration case study", "ERP integration", "EDI integration", "integration architecture"]
image: /img/previews/case-studies.png
---

Items and their prices are needed by the web shop, by the warehouse and by reporting, and each of them goes to the ERP on its own to fetch them. This case follows an organization as it replaces those direct reads of a core system with one stream of complete facts, `erp.item.changed`, and a copy per consumer.

:::note[Reference scenario]
This case is one of the reference scenarios of the model.
:::

## The situation before

Three consumers, three ways of reading the same item master:

| Consumer | How it reads today | Consequence |
|---|---|---|
| Web shop | Calls the ERP for each product page | The ERP load follows the traffic of the web shop |
| Warehouse (WMS) | A nightly extraction written by the WMS team | Items created during the day are unknown until the next night |
| Reporting | Direct reads of the ERP database | A change of the ERP tables breaks the reports |

Every new consumer adds load. Nobody on the ERP team can say who reads what, and they find out the hard way. When reporting asks for a new field, it turns out that a tool they had never heard of reads their tables directly, so that any change to those tables (a renamed column, a split table at the next upgrade) now risks breaking reports the ERP team cannot even see. The web shop, meanwhile, multiplies its calls with its traffic, and the WMS lives a day behind on new items.

![Three consumers read the same items in three ways, and the ERP team sees none of them](/img/diagrams/314-item-three-readers.drawio.png)

## What makes it difficult

- **The ERP must stay the only source of truth** for items, and no consumer may correct an item in its copy.
- **Consumers need fast reads**, and do not want to depend on the availability of the ERP.
- **A notification is not enough.** "Item 4711 changed" sends every consumer back to the ERP, which brings the load back.
- **New consumers will come.** The solution must serve the next one without work on the side of the ERP.
- **Moving consumers takes time.** The old direct reads cannot be cut on day one.

![An event that carries the complete item keeps consumers away from the ERP](/img/diagrams/315-item-full-fact.drawio.png)

## The target

![Before, three consumers read the ERP directly; after, cnx-erp publishes complete items and each consumer reads its own copy](/img/diagrams/24-shared-item-master.drawio.png)

In the target, `cnx-erp` captures item changes (from the change log of the ERP, or by polling with a resume point) and publishes `erp.item.changed` with the complete item in the published language. Consumers stop reading the ERP. Each keeps its own copy, fed by the events, and reads that.

| Element | Owner |
|---|---|
| The ERP and its tables | ERP team |
| The connector and the stream `erp.item.changed` | ERP team, as owner of the connector |
| The schema of Item in the published language | Product domain, under the design authority |
| Each local copy | The consumer that keeps it |

## Walking through the change

**Publishing.** It starts on the ERP side, where the ERP team extends its connector to capture item changes. Every event carries the full item and is keyed by the item code, so the changes of item 4711 stay in order however many partitions the topic has. Writes that the connector makes itself on behalf of flows are recognized and not republished.

**Initializing.** A newcomer loads the last state of each item from a compacted topic or an initial extraction, then follows the events.

**Serving a new consumer.** Reporting finds the stream in the catalog and asks for read access, stating the stream, the expected volume, the criticality and whether the data is sensitive. Approval comes from the owner. On the ERP side nothing is developed, and the load stays flat.

**Retiring the old reads.** As soon as a consumer reads its copy, its direct access goes, whether the database account of reporting, the nightly extraction of the WMS or the per-page calls of the web shop. Until the last of them is withdrawn, the catalog keeps them listed as remaining direct accesses.

**Checking.** Can a lost event leave a copy wrong without anyone noticing? A periodic reconciliation answers that for the copies that matter (the web shop first), comparing them with the ERP and alerting above a threshold of gaps.

![A consumer moves from the ERP to its copy in five stages](/img/diagrams/316-item-moving-a-consumer.drawio.png)

![A new consumer is served without any work on the side of the ERP](/img/diagrams/317-item-new-consumer.drawio.png)

## Design decisions

| Decision | Alternative set aside | Why |
|---|---|---|
| Events carry the full item | A notification with the item code only | Consumers do not call the ERP back ([C3](/principles/c-circulation)) |
| One producer, the ERP connector | Each consumer extracts what it needs | One source of truth, one place that knows the ERP tables ([B4](/principles/b-contracts-and-data), [A3](/principles/a-separation-of-responsibilities)) |
| Copies are read-only | Consumers enrich their copy and republish it | Two sources of truth end up disagreeing ([B4](/principles/b-contracts-and-data)) |
| A schema owned by the product domain | Each consumer defines its own Item | One meaning per field, under a versioned contract ([B2](/principles/b-contracts-and-data), [B3](/principles/b-contracts-and-data)) |
| A reconciliation for the critical copies | Trusting the stream | A lost event creates a silent gap ([E6](/principles/e-reliability)) |

![A copy is derived from the stream and never becomes a second source](/img/diagrams/318-item-read-only-copies.drawio.png)

## When something goes wrong

| Failure | What happens | Who is told |
|---|---|---|
| A consumer is down for a day | It resumes from where it stopped; the retention of the stream covers the outage | Owner of the consumer |
| The change capture stops | The absence alert fires when no change is seen over a period during which there always are some | ERP team |
| A copy drifts from the ERP | The reconciliation reports the gap | Owner of the copy |
| The schema of Item must change incompatibly | A new version is published beside the old one until every consumer has moved | Product domain and consumers |

![A consumer down for a day resumes from where it stopped](/img/diagrams/319-item-consumer-outage.drawio.png)

## Governance applied

- Reporting asks for read access to `erp.item.changed`; the owner of the stream, the ERP team, approves without developing anything ([A4](/principles/a-separation-of-responsibilities)).
- The former direct reads of the ERP are listed and withdrawn once their consumers have moved ([F4](/principles/f-governance)).
- Each access is read-only, per application, never shared between teams, and reviewed periodically. An access without observed traffic is proposed for removal.
- Reporting copying the stream into a "private" stream of its own would duplicate an event already published, which is a sign of bad reuse and is refused.

![Who owns each part of the shared item master](/img/diagrams/320-item-owners.drawio.png)

## Principles at work

| Principle | Where |
|---|---|
| [B4](/principles/b-contracts-and-data) | The ERP stays the source of truth; copies are derived |
| [C2, C3](/principles/c-circulation) | Reference data circulates as complete events |
| [C5](/principles/c-circulation) | The connector does not republish its own writes |
| [D1](/principles/d-triggering) | The data change belongs to the ERP connector |
| [E6](/principles/e-reliability) | Reconciliation of the critical copies |
| [F4](/principles/f-governance) | Direct reads listed and retired |

## See also

- [Reference data distributed by events](/patterns/reference-data-by-events)
- [Change capture at the connector](/patterns/change-capture-at-the-connector)
- [A direct access request that was refused](/case-studies/refused-direct-access)
