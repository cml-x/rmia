---
title: "Governance of an Integration Estate (Principles F1 to F6)"
sidebar_label: "F · Governance"
sidebar_position: 6
description: "Principles F1 to F6 keep an integration estate declared, checked by machines, traceable end to end, compared with reality, product-neutral and explicit about derogations."
keywords: ["integration principles", "integration architecture", "integration governance", "event-driven architecture"]
image: /img/previews/principles.png
---

Six principles keep the estate readable and its rules applied. Machines check most of them, and a committee only decides what no check can settle.

![The six principles of family F around the catalog, with declarations, automatic checks, derogations, traces and the observed map](/img/diagrams/138-f-family-overview.drawio.png)

| Id | Principle | Level |
|---|---|---|
| F1 | Declared or nonexistent | must |
| F2 | Executable rules over committees | should |
| F3 | End-to-end traceability | must |
| F4 | The declared map is compared with reality | should |
| F5 | Technology neutrality | must |
| F6 | Explicit derogation | must |

Families A to E describe a good estate. This one is about keeping it good. Estates degrade one reasonable exception at a time (an access opened for a deadline, a schedule added in a hurry, a direct read "just for a pilot"), each one small, none written down. Governance therefore has two jobs in this model. Every element becomes visible before it exists, and following the rules stays cheap enough that nobody gains by going around them.

## F1 · Declared or nonexistent

**Level: must.** A component, a contract, a trigger or an access exists only if it is declared in a versioned catalog. What is not declared can be neither deployed nor authorized.

![A change that carries its declarations is deployed; an access opened by hand is refused](/img/diagrams/139-f1-declared-or-nonexistent.drawio.png)

### Why

Declare first, or the estate stops being readable. Documentation written afterwards is late by nature, and nothing checks it. When the deployment requires the declaration, the declaration is current by construction, because without it nothing runs.

From those declarations the catalog is built, and it answers what every integration team gets asked. Who uses `cnx.erp.customer.read`? What does `sales-flow` depend on? Who owns `erp.item.changed`, and what breaks if the ERP stops?

### What it looks like

| Conforms | Does not conform |
|---|---|
| A new flow, its topics, its access rights and its catalog entry are in the same change | An access opened "temporarily", by hand |
| A deployment without a catalog entry is refused | The catalog is updated by a script once a month |
| The catalog is generated from the declarations | The catalog is a wiki page maintained by one person |

### What goes wrong without it

For a pilot, someone opens an access to the ERP by hand. The pilot ends and the access stays. Two years later, during the [ERP replacement](/case-studies/erp-replacement), a forgotten service breaks; what it did, and who owned it, nobody knows.

### Hard cases

- Historical elements that predate the catalog are declared retroactively, with an owner and a status. Until then they are derogations ([F6](#f6--explicit-derogation)).
- Declaring takes effort. The declaration format is kept short, and as much as possible is derived from what the code already says.

### How to verify

- An automatic comparison between the catalog and what is deployed.
- No access right without a matching declaration.

## F2 · Executable rules over committees

**Level: should.** Every rule of this model that can be checked automatically is checked automatically. The design authority handles only the decisions that cannot be automated: a new system, a change to a published language, a derogation.

![Rules a machine can check are checked at every change; the design authority decides the others](/img/diagrams/140-f2-machine-or-authority.drawio.png)

### Why

Slow governance gets bypassed. A board meeting every two weeks adds up to two weeks to each change it approves, and teams learn to shape their changes so they escape review (usually for the worse).

A check in the pipeline answers in minutes, gives everyone the same answer and states its reason. The design authority keeps its time for decisions that need judgment, the only ones where a person is worth the wait.

### What it looks like

| Checked automatically | Decided by the design authority |
|---|---|
| Call permissions follow [C1](/principles/c-circulation) | Integrating a new system |
| Schemas evolve compatibly ([B3](/principles/b-contracts-and-data)) | A new published language or a change of meaning |
| Each trigger is declared ([D2](/principles/d-triggering)) | A derogation from a must principle |
| Each component has an owner ([A4](/principles/a-separation-of-responsibilities)) | Opening an outgoing path toward an external system |

### What goes wrong without it

Suppose every new event schema needs an architecture review, and the board is busy. Teams start publishing events with a generic schema (`payload: string`) that escapes review. Within a year, half the streams of the estate carry unreadable payloads.

### Hard cases

- Some rules cannot be checked yet. The list of principles states, for each one, whether it is checked automatically, by review, or not yet ([conformance checklist](/model/conformance-checklist)).
- The design authority can itself become a bottleneck as the estate grows. [Q6](/model/limits-and-open-questions) asks when it must be split by domain.

### How to verify

- For each principle, the list states whether it is checked automatically, by review, or not yet.
- Time from request to decision is measured for each kind of decision.

## F3 · End-to-end traceability

**Level: must.** Each message carries the identifier of the integration chain that caused it. Any chain can be rebuilt from its trigger to its effect.

![The identifier created by the entry crosses the flow, the event and the connector, and gives one trace](/img/diagrams/141-f3-end-to-end-traceability.drawio.png)

### Why

Without a chain identifier, asynchronous exchanges leave effects nobody can explain. An invoice exists. Which closing created it, from which extraction, for which deliveries? A parcel left the warehouse; from which order, received in which file? Every component knows its own step, and a shared identifier is the only thread between them.

Event loops ([C5](/principles/c-circulation)) and slow chains are found the same way, as one identifier seen many times on the same object or steps hours apart in the traces.

### What it looks like

| Conforms | Does not conform |
|---|---|
| The entry creates the identifier; every event, call and log of the chain carries it | An event published with no reference to the order or the file it came from |
| The identifier travels in message headers on the bus | The identifier is lost when the flow publishes an event |
| A trace shows the chain from the web shop to the warehouse | Each team has its own logs, with its own identifiers |

### What goes wrong without it

A customer receives a parcel they never ordered, and support wants to know where it came from. The warehouse has a preparation number; the ERP, an order number; the web shop, a basket number. Connecting them takes two days and three teams.

### Hard cases

- Chains that branch (one file produces four hundred orders) keep the identifier of the file and add one per order.
- Chains that join (a closing aggregates thousands of deliveries) record the identifiers they aggregate, or at least where to find them.
- An identifier crosses partner boundaries only if the partner's format allows it. Inside the organization, it is mandatory.

### How to verify

- A check that the identifier is present in each contract.
- A sample of effects is traced back to their trigger regularly.

## F4 · The declared map is compared with reality

**Level: should.** The exchanges observed are compared continuously with the exchanges declared. An exchange observed and not declared is an anomaly; an exchange declared and never observed is a candidate for removal.

![Yam walks a route drawn on a map; a dashed track outside the map is not declared](/img/illustrations/the-declared-map.svg)

![The declared map and the observed map are compared, with three kinds of gap and an action for each](/img/diagrams/142-f4-declared-and-observed-map.drawio.png)

### Why

Left uncompared, documentation and reality drift apart. Some exchanges escape even [F1](#f1--declared-or-nonexistent), such as an access opened before the catalog existed, a path left open by mistake or a consumer that quietly stopped consuming. The observed map of calls and reads shows what really happens, and comparing it with the declared one shows where the declarations are wrong.

### What it looks like

| Gap | What it means | Action |
|---|---|---|
| Observed, not declared | An access no one approved | Investigate, then declare or close |
| Declared, never observed | An access no one uses | Propose removal to its owner |
| Declared, observed at a very different rate | A volume assumption that no longer holds | Review capacity and quotas |

### What goes wrong without it

According to the catalog, reporting reads `erp.item.changed`. It stopped a year ago and went back to reading the ERP database, with an account no one remembers. Accurate as far as it goes, the catalog is wrong about what matters.

### Hard cases

- Observing every exchange has a cost. Sampling is acceptable for volumes; presence or absence of an arc must be complete.
- An exchange observed rarely (a yearly closing) looks unused most of the year. The comparison uses the declared frequency.

### How to verify

- A periodic report of the gaps.
- Each gap has an owner and a status.

## F5 · Technology neutrality

**Level: must.** The model depends on no product. Each implementation provides a mapping table that gives, for each principle, the mechanism that realizes it.

![A mapping table links each principle to the mechanism of one implementation, and can be filled for another](/img/diagrams/143-f5-technology-neutrality.drawio.png)

### Why

Products change faster than principles, and a model tied to a product dies with it. Define the integration model as "how we use product X", and replacing X means redefining it, losing the reasoning behind each rule on the way.

Keeping both is the job of the mapping table. Principles say what must hold, the table how this implementation makes it hold; replace a product and only the table changes.

### What it looks like

| Principle | Mechanism in one implementation |
|---|---|
| [A3](/principles/a-separation-of-responsibilities) | Network rules and technical accounts accept the connector only |
| [C1](/principles/c-circulation) | Declared call permissions in the service mesh |
| [D4](/principles/d-triggering) | A lease taken by the scheduled route |
| [E3](/principles/e-reliability) | An error queue per domain with alerts |

### Hard cases

- Some principles are easy to realize with one product and hard with another. The table records how far each one is realized.
- An organization may use several products for the same role. Each has its line in the table.

### How to verify

- The mapping table exists and leaves no **must** principle without a mechanism. See the [principle-to-mechanism mapping table](/reference-implementation/principle-to-mechanism-mapping) of the reference implementation.

## F6 · Explicit derogation

**Level: must.** Every derogation from a **must** principle is written down, justified, approved, dated, and given a review date.

![A derogation is recorded in the register and ends, at its review date, renewed, closed or turned into a project](/img/diagrams/144-f6-explicit-derogation.drawio.png)

| A derogation records | Example |
|---|---|
| The principle concerned | C1 |
| The case and its reason | A partner portal reads stock directly, for a pilot of three months |
| Who approved it | The design authority |
| Its date and its review date | Approved on a date, reviewed three months later |

### Why

Left implicit, a derogation becomes the new rule. The first team reading the ERP directly sets a precedent, the second cites it, and by the fifth the principle is gone in practice. Written down, a derogation stays an exception, with a reason, an end date and someone who will ask whether it is still needed.

There is information in derogations, too. When one principle collects many of them, either it is wrong or it lacks a pattern that would make it easier to follow. Through the register, the model learns from its own exceptions.

### What it looks like

| Conforms | Does not conform |
|---|---|
| The pilot's direct read is in the register, with its review date | The pilot's direct read is known only to the team that built it |
| At the review date, the derogation is renewed, closed or turned into a project | The review date passes and nothing happens |
| A principle with many derogations is discussed by the design authority | Derogations are counted, never read |

### Hard cases

- A derogation renewed many times is a permanent exception. It is either accepted as such, with its reason, or replaced by a plan to end it.
- **Should** principles do not need a formal derogation; not following them is a choice the team explains in its design.

### How to verify

- A register of derogations, reviewed at each review date.
- No expired derogation without a decision.

## How the six principles work together

| Pair | Relation |
|---|---|
| F1 and F4 | F1 says what should exist; F4 checks what does |
| F1 and F2 | Declarations are what automatic checks read |
| F2 and F6 | Machines enforce the rules; people decide the exceptions |
| F3 and [E3](/principles/e-reliability) | A failed message with its chain identifier can be traced and replayed |
| F5 and every family | The principles stay; the mechanisms that realize them change |

Governance can become the work itself. To keep it light, the model moves everything checkable to machines and asks people only what needs judgment. Any rule that costs more to follow than to bypass will be bypassed, and keeping that from happening is the whole job.

## See also

- [Conformance checklist of an integration chain](/model/conformance-checklist)
- [Limits, trade-offs and open questions](/model/limits-and-open-questions)
- [A direct access request that was refused](/case-studies/refused-direct-access)
- [Governance roles, catalog and observability](/reference-implementation/governance-roles-and-catalog), in the reference implementation
