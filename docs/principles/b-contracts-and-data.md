---
title: "Contracts and Data in Integration (Principles B1 to B4)"
sidebar_label: "B · Contracts and Data"
sidebar_position: 2
description: "Principles B1 to B4 make components depend on contracts, give each domain a published language, keep contracts compatible and data with one source of truth."
keywords: ["integration principles", "integration architecture", "integration governance", "event-driven architecture"]
image: /img/previews/principles.png
---

What do components agree on, and where does each piece of data come from? Four principles answer. With them, a component changes at its own pace without breaking those that depend on it, and one fact is never told two different ways in two places.

![The four principles of family B, in which provider and consumer meet through a published contract](/img/diagrams/108-b-family-overview.drawio.png)

| Id | Principle | Level |
|---|---|---|
| B1 | Depend on contracts, never on components | must |
| B2 | One published language per domain | should |
| B3 | Contracts evolve compatibly | must |
| B4 | One source of truth per piece of data | must |

Seen from far enough, an integration estate is a set of promises. `cnx-erp` promises operations. The producer of `erp.item.changed` promises a stream of events in a given schema, and the ERP, as master, promises to be right about the items it owns. This family says what such promises cover, who owns them, how they may change and what a consumer may rely on.

Everything else may change without notice.

## B1 · Depend on contracts, never on components

**Level: must.** A component depends only on the published contracts of other components, never on their implementation, their internal data or their technology.

![The flow calls the contract of the connector and never reads its cache table](/img/diagrams/109-b1-contracts-not-components.drawio.png)

### Why

On one side sits what a component has agreed to keep stable (operations, events, their schemas, error codes, delays). On the other, what it may change freely, from its code and storage to its libraries and hosting. Rely on the second and every internal change of the producer turns into a coordinated delivery; soon the producer cannot evolve without asking everyone first.

Contracts make dependencies visible as well. Calling a published operation shows up in the catalog and in the access rights, whereas reading an internal table, or the order of fields in a log line, shows up nowhere until the day it breaks.

### What it looks like

| Conforms | Does not conform |
|---|---|
| The flow calls the operation "read stock" of the connector | The flow reads the cache table of the connector because it is faster |
| The consumer uses the fields documented in the schema | The consumer relies on a field that "has always been there" but is not in the schema |
| The consumer handles the error codes listed in the contract | The consumer parses the text of error messages |
| The consumer tests its expectations against the contract | The consumer tests against a copy of the producer's code |

### What goes wrong without it

Picture a connector that keeps its cache in a table, read directly by a reporting job. To cut latency, the connector team moves the cache to memory. For a week the reports come back empty before anyone notices, which is how the connector team learns it had a consumer it had never heard of.

### Hard cases

- Behavior that is observed but not promised (an ordering, a delay, a field that happens to be filled) is part of the implementation. If a consumer needs it, it asks for it to be added to the contract.
- Shared libraries carry implementation. A library that contains the schemas of a contract is acceptable; a library that contains the logic of a producer couples its consumers to that logic.

### How to verify

- Contract tests written from the needs of the consumers run against each new version of the producer.
- No component has access to the storage of another one, which means no shared database account and no shared bucket with write rights.

## B2 · One published language per domain

**Level: should.** The shared model is the set of the published languages of the domains, and there is no single model for the whole enterprise. A shared object such as the customer may have one representation per domain; its master system publishes the reference version.

![Sales and logistics each publish their language; a flow of logistics translates one into the other](/img/diagrams/110-b2-one-language-per-domain.drawio.png)

### Why

A single enterprise model promises one language for everybody. Domains, though, see shared objects differently. For sales a customer has a delivery address and a credit limit, for finance a billing entity and a payment term, for marketing consents and segments. One model has to hold all of it, so every field turns optional and every change needs every domain's agreement. The result is a bottleneck that each domain puts up with, the criticism most often made of enterprise canonical models.

Per domain, a language stays coherent, because one domain decides what its words mean, and its owner changes it at that domain's pace.

### What it looks like

| Conforms | Does not conform |
|---|---|
| Sales publishes `Order` and `Customer` as sales sees them | A `Customer` schema with two hundred optional fields, so that everyone is satisfied |
| Logistics publishes `ShipmentTracking` with its own statuses | Each carrier's statuses are passed through as they are |
| A flow of logistics translates a sales `Order` into a logistics `Shipment` explicitly | A flow of logistics uses the sales `Order` as if it were its own, and breaks when sales changes it |

### What goes wrong without it

Take an enterprise `Product` model, two years after its adoption. It has 180 fields, and each consumer uses about fifteen. One change requested by e-commerce needs six teams to approve it and takes a quarter. So e-commerce starts publishing its own product events on the side, and the organization now owns two models (the enterprise one and the unofficial one).

### Hard cases

- When no system is clearly the master of a shared object, B2 does not say who owns it. [Q4](/model/limits-and-open-questions) records the question; a dedicated reference-data domain is one answer.
- A domain may publish its language in several versions during a migration ([B3](#b3--contracts-evolve-compatibly)). Two versions of one language are still one language with one owner.
- A very small organization may have a single domain. B2 then gives a single language, and that is consistent with the principle.

### How to verify

- Each schema has an owning domain in the registry.
- When a flow consumes the language of another domain, it translates it explicitly into its own. That translation between published languages is allowed in a flow, since [A1](/principles/a-separation-of-responsibilities) concerns external formats only.
- New schemas are reviewed for meaning, not only for form, before their first publication ([F2](/principles/f-governance)).

## B3 · Contracts evolve compatibly

**Level: must.** A published contract evolves in a compatible way. A breaking change creates a new version, which runs beside the old one until the use of the old one has been measured down to zero.

![A compatible change replaces the version in place; a breaking change creates a version that runs beside the old one until its use is zero](/img/diagrams/111-b3-versions-side-by-side.drawio.png)

### Why

Every consumer delivers at its own pace. Impose a breaking change and they all have to deliver together, on the producer's date, with the slowest of them setting the pace of the estate. Two versions side by side move that cost to the producer, who knows the change best, while each consumer moves when it can.

Retiring the old version safely takes a measurement. Without one, it is kept forever because no one dares remove it, or removed too early because someone assumed it was unused.

### What it looks like

![A change every current consumer can ignore is compatible; any other creates a new version](/img/diagrams/113-b3-compatible-or-breaking.drawio.png)

| Compatible | Breaking |
|---|---|
| Adding an optional field | Removing or renaming a field |
| Adding a value to a list that consumers are told to accept unknown values from | Adding a value to a closed list that consumers check |
| Relaxing a constraint on input | Tightening a constraint on input |
| Adding an operation | Changing the meaning of an existing field |

### What goes wrong without it

To make its meaning clearer, the sales team renames `deliveryDate` to `requestedDeliveryDate`. Still reading the old name, the warehouse connector receives no date at all and schedules every preparation for the same day. Good idea, wrong way.

### Hard cases

- A change of meaning without a change of form passes every compatibility check, as when an amount moves from net to gross or a date moves from local time to UTC. [Q9](/model/limits-and-open-questions) records it. Until it is solved, such a change is treated as breaking and gets a new version.
- An event stream with long retention keeps old messages in the old schema. A consumer that replays from the start must read both versions.
- Some consumers are outside the organization and cannot be measured. Their old version is retired on a date announced in advance.

### How to verify

- An automatic compatibility check at each publication of a schema or an operation.
- Use measured per version, as calls per operation version and reads per schema version.
- No version retired while its measured use is above zero, except on an announced date.

## B4 · One source of truth per piece of data

**Level: must.** Each piece of data has one master system. Local copies are derived from it. They are never modified locally and never republished as the truth.

![The ERP is the master of the item; copies are fed by its events and are never corrected locally](/img/diagrams/112-b4-one-source-of-truth.drawio.png)

### Why

Asynchronous exchanges ([C2](/principles/c-circulation)) multiply local copies on purpose (items in the web shop, customers in the warehouse, everything in reporting). Trouble starts once a copy is corrected locally and the correction spreads. Two places then tell two truths, and when they disagree nobody can say which one is right.

B4 keeps copies honest. Because a copy holds nothing its master lacks, it can be rebuilt from the master at any time; a wrong value is fixed in the master and reaches every copy through the same stream.

### What it looks like

| Conforms | Does not conform |
|---|---|
| The web shop keeps a copy of items fed by `erp.item.changed` | The web shop corrects an item description in its copy and publishes it |
| A wrong price is corrected in the ERP, and the event updates every copy | The pricing flow overrides a price in its copy "until the ERP is fixed" |
| A domain enriches an object and publishes the enrichment as its own fact (`marketing.item.segmented`) | A domain adds fields to the master's object and republishes it under the master's name |

### What goes wrong without it

Tired of waiting for the ERP team, the web shop team corrects a misspelled item name in its copy. That night the item changes in the ERP and the correction is overwritten. Second attempt, now with a rule that ignores the ERP for that field. A year later the web shop shows names that exist nowhere in the ERP, and no one remembers why.

### Hard cases

- Enrichment is allowed when it is published as a new fact owned by the domain that produces it. What is forbidden is changing the master's fact.
- When a master system is slow to correct a value, the fix is a request to its owner ([A4](/principles/a-separation-of-responsibilities)). A local override is a derogation, written down with a review date ([F6](/principles/f-governance)).
- Two systems may each be master of different fields of the same object, for instance the ERP for the price and the content system for the description. Each field has one master; the object as a whole may have several.

### How to verify

- One producer of events per object or per field.
- No write into a local copy other than its feed of events.
- Reconciliation of critical copies against their master ([E6](/principles/e-reliability)).

## How the four principles work together

| Pair | Relation |
|---|---|
| B1 and B3 | B1 says consumers rely on contracts only; B3 says the contracts they rely on do not break under them |
| B2 and B3 | Each domain changes its own language at its own pace, compatibly |
| B2 and B4 | A domain publishes the reference version of the objects it masters; other domains translate it, never correct it |
| B4 and [C3](/principles/c-circulation) | Complete facts let consumers keep copies without calling the master back |
| B4 and [E6](/principles/e-reliability) | A copy derived from a master is checked against it, never trusted |
| B1 and [A3](/principles/a-separation-of-responsibilities) | The contract of a connector is the only way into its system |

This family's tension lies between B2 and the wish for one shared vocabulary. Translating each other's languages explicitly costs domains effort, and the effort shows. The model accepts that cost, since an explicit translation can be read, tested and owned, while an implicit agreement on a shared model offers none of the three.

## See also

- [Lifecycle of components and contracts](/model/lifecycle-of-components-and-contracts)
- [Reference data distributed by events](/patterns/reference-data-by-events)
- [Shared item master](/case-studies/shared-item-master)
- [E · Reliability](/principles/e-reliability), E6 on the reconciliation of local copies
