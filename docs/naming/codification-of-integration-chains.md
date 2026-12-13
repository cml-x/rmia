---
title: "Codification of Integration Chains"
sidebar_label: "Chain codification"
sidebar_position: 4
description: "A stable code for each end-to-end integration chain, owned by its domain, used in the catalog, changes and run books, and mapped to legacy interface codes."
keywords: ["naming conventions", "integration naming", "Kafka topic naming", "Apache Camel route naming", "integration catalog", "integration architecture"]
image: /img/previews/naming.png
---

Component names answer the question "what is this piece?". Many conversations are about something else, such as the web order capture, the monthly billing close or the price publication to the stores. Each of these is an integration chain that crosses an entry, one or more flows, connectors and topics, and it needs a handle of its own that survives when its components change. That handle is a code.

A code is short, stable and meaningless outside the catalog, which is precisely what a name must not be. Keep the two apart.

![A chain code designates the whole chain; component names designate its pieces](/img/diagrams/483-naming-chain-code.drawio.png)

## The form of a code

A chain code is written `<DOMAIN>-<number>`, for example `SAL-012` for the web order capture or `BIL-003` for the monthly billing close. Its prefix is a short form of the domain code, in capitals so that a code is never mistaken for a component name in a sentence or a log. Numbers are allocated by the domain in sequence and never reused, even after the chain is retired.

| Part | Rule | Example |
|---|---|---|
| Prefix | Short form of the domain that owns the chain, fixed in the domain vocabulary | `SAL` for `sales`, `BIL` for `billing` |
| Number | Allocated in sequence by the domain, never reused | `012` |
| Owner | The owner of the domain's process, recorded in the catalog | Sales domain owner |

Which domain owns a chain? The one whose decision it carries ([D1](/principles/d-triggering)). The web order capture belongs to sales even though logistics consumes its event, and the monthly billing close belongs to billing although it runs against the ERP.

![The code belongs to the domain whose decision the chain carries](/img/diagrams/484-naming-code-ownership.drawio.png)

## Chain codes in a group

In a group of subsidiaries, two forms compete. A group-wide code, `SAL-012`, with the entities where the chain runs recorded as an attribute in the catalog. Or an entity-prefixed code, `FR-SAL-012`, allocated by the subsidiary.

The choice follows ownership, as for the domain prefix. A code identifies a chain design and its owner, so one design gets one code:

| Situation | Code | Why |
|---|---|---|
| One design, deployed for several entities (the web order capture of every country, built by the group sales team) | `SAL-012`, entities as a catalog attribute | One owner, one change history; an incident in Germany and one in Spain are incidents of the same chain |
| A design local to a subsidiary (its own systems, its own team) | `FR-SAL-012` | The subsidiary owns it and numbers it without asking the group |
| A chain required by one country's regulation | `FR-BIL-004` | Owned locally, retired when the regulation changes, never shared |

The recommendation is to start from group-wide codes and add the entity prefix only for designs a subsidiary owns. The prefix comes from the entity vocabulary (the ISO code when the entity is a country subsidiary), in capitals like the rest of the code. A chain that moves from local to group ownership, as happens when a subsidiary's solution is rolled out to others, gets a group code and keeps the local one as a replaced code.

![Group-wide codes for shared designs, entity prefixes for local ones](/img/diagrams/455-naming-group-chain-codes.drawio.png)

## Where the code is used

Wherever people talk about the chain as a whole, its code goes too:

| Place | Use of the code |
|---|---|
| Catalog | One entry per chain, with its trigger, components, topics, owner and service levels |
| Change requests | "SAL-012: add the gift-wrap option" scopes the change and its review |
| Run books and alerts | The alert on `sales-flow` tells which chains are affected |
| Incident reports | The impact is stated in chains, which is what the business understands |
| Labels and traces | The `chain-id` label of a component serving one chain; the code beside the chain identifier in traces |

Do not confuse the chain identifier with the chain code. An identifier ([F3](/principles/f-governance)) is a value created per execution, for one order, one file, one run; it follows a single journey through the components. A code identifies the chain design, the same for every execution. A trace therefore carries both, the identifier to follow this order and the code to know which chain it went through. A component that serves several chains carries no single code in its labels; the catalog lists its chains.

![The chain identifier follows one execution; the chain code names the design](/img/diagrams/485-naming-identifier-vs-code.drawio.png)

## The code survives the components

When `cnx-orion` is replaced by the connectors of the next ERP, the chain `SAL-012` keeps its code, its catalog entry and its history of incidents. Comparing the error rate before and after the [ERP replacement](/case-studies/erp-replacement) is a query on one code. Without it, the comparison would need a mapping from old component names to new ones, written by someone who remembers both.

A chain is split or merged like a component is renamed, by a governed change in which the new codes are declared, the old one is marked as replaced by them, and its number stays reserved.

![The chain keeps its code when its connectors are replaced](/img/diagrams/486-naming-code-survives.drawio.png)

## Legacy interface inventories

Most organizations already have an inventory, often from a former integration platform or a spreadsheet maintained by a support team. It lists point-to-point interfaces coded `IF-0042`, `INT-SAP-117`, one per pair of systems and per direction. Those codes are known by the people who run the estate today, and they appear in tickets, contracts with service providers and audit reports.

They are mapped, never renamed in one go. Each legacy code is recorded in the catalog against the chain that now carries it; one chain often replaces several legacy interfaces, since point-to-point exchanges between three systems become one flow and its connectors. Legacy codes remain searchable for as long as tickets or contracts quote it, and disappears from new documents only.

| Legacy interface | Described as | Now carried by |
|---|---|---|
| `IF-0042` | Web shop to ERP, orders | `SAL-012` |
| `IF-0043` | ERP to WMS, orders to prepare | `SAL-012` |
| `IF-0107` | ERP to web shop, stock levels | `SAL-015` |

The codes in this table are illustrative.

![Several legacy point-to-point interfaces map to one chain](/img/diagrams/487-naming-legacy-mapping.drawio.png)

## A code is never a name

A chain code never becomes part of a component, topic or route name. `sal012-flow` or `sal-012.order.created` would tie a component to one chain, while components are reused across chains. `cnx-orion-sales` serves the web order capture, the EDI orders of the distributor and the price publication. The day a second chain uses the component, the name lies.

Conversely, a chain is not designated by the name of its main component in documents, because "the sales-flow chain" says nothing about which of its processes is meant.

## See also

- [Naming rules for integration components](/naming/naming-rules)
- [Anatomy of an integration chain](/model/integration-chain-anatomy)
- [Governance (principles F1 to F6)](/principles/f-governance)
- [Adapting the naming conventions to an organization](/naming/adapting-naming-to-an-organization)
