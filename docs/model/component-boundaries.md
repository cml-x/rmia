---
title: Component Boundaries per Role
sidebar_position: 5
description: "How entries, business flows and connectors are divided into deployable components, and what the boundary of each role protects."
keywords: ["integration architecture", "layered integration model", "entries", "business flows", "connectors", "event bus"]
image: /img/previews/model.png
---

What a role protects decides how it is divided. An entry shields the rest of the estate from an external format; a connector shields a system; a business flow guards the coherence of a process. Cut along any other line and the coupling the model removes comes straight back.

For each role, the sections below give its unit of division, the secondary criteria that justify splitting further, the signs of a wrong boundary, and one test that tells a correct division from a wrong one.

![Each of three typical changes touches one component, with a partner format changing its entry, a business rule its flow and an ERP upgrade its connectors](/img/diagrams/07-component-boundaries.drawio.png)

| Role | Unit of division | Secondary criteria | Anti-patterns | Owner |
|---|---|---|---|---|
| Entry | One emitter and its format | A standard shared by several emitters (one profile per emitter, in configuration); an internal channel (web site, mobile application) | Division by business process; a catch-all entry for every file; one entry per message type of the same emitter | The team that runs the channel or the relationship with the partner |
| Business flow | One business process of a domain | Pace of change, criticality, volume | One flow per pair of systems (an "ERP-CRM flow"); a flow that crosses several domains | The business domain, with a business owner and a technical owner |
| Connector | One system, or one domain of a large system | Load, delivery pace, team, criticality | Division by consumer (one connector for reporting, another for the web site); two connectors for the same object | The team that knows the system |

## Why the unit follows what the role protects

![A good boundary gives a component one reason to change](/img/diagrams/180-one-reason-to-change.drawio.png)

Good boundaries gather the reasons to change in one place. Entries change when their emitter changes, which makes the emitter their unit. For connectors that unit is the system, since they change with it. Business flows change with their process, and the process is therefore their unit.

Pick any other unit and one reason to change gets spread over several components, or several reasons get packed into one. Consider a flow named after a pair of systems ("ERP-CRM flow"). It changes when either system changes, and again whenever a process using both of them changes, with no single owner able to decide for it. Or take a connector built for one consumer. The day a second consumer arrives, access to the system is duplicated and [A3](/principles/a-separation-of-responsibilities) is broken.

## Entries

![An entry per emitter and format, never per message type](/img/diagrams/181-dividing-entries.drawio.png)

Same format, same entry; a format of its own, an entry of its own. Onboarding a partner that speaks a standard format means adding a profile, without writing code.

So the standard is the test. Twenty distributors sending orders in one EDI standard, with small variations in optional segments, make twenty profiles of `edi-gateway`. A carrier whose tracking files follow a format of its own gets its own entry, unless the format is close enough to an existing tracking entry to be handled there as a new source in configuration (the path taken in [onboarding a new carrier](/case-studies/onboarding-a-carrier)).

Further splits follow differences in the conditions of reception:

- the security differs, such as a channel reached from the internet and one reached only from the internal network;
- the owner differs, such as the web shop team and the partner relations team;
- the volume or the criticality differs enough that one must not slow down the other.

Splitting by message type, for one emitter, is never justified. Orders, cancellations and acknowledgments from one distributor share its format, its credentials and its window, so three entries would simply hold three copies of that knowledge.

## Business flows

![Two flows in one domain when their rules change at a different pace](/img/diagrams/182-dividing-business-flows.drawio.png)

When a process crosses domains (order, then delivery, then invoice), it becomes one flow per domain, linked by events such as `sales.order.created`. Inside its domain a flow orchestrates. Across domains, flows answer each other through events, which is choreography, and [F3](/principles/f-governance) keeps the end-to-end chain visible.

Inside one domain, a process may still need more than one flow when secondary criteria pull apart:

| Criterion | Example of a split | Why |
|---|---|---|
| Pace of change | Web order capture and EDI order capture in sales, as `sales-flow` and `edi-sales-flow` | The web rules change with each campaign; the EDI rules change with the contracts of distributors |
| Criticality | The billing close and the daily billing of urgent orders | The close is class 1 once a month; a failure of the daily billing must not compete with it |
| Volume | A nightly reconciliation of every item and the capture of single orders | A batch of a million lines must not delay an order waiting for an answer |

Conversely, two flows that always change together, for the same reason and under the same owner, are really one. Splitting them buys coordination costs and protects nothing.

Calling another flow to reuse its code is ruled out ([C1](/principles/c-circulation)). Shared logic belongs in a library both include, in the published language as a rule of the domain, or in a third flow triggered by an event.

## Connectors

![A connector is split by domain, and each object moves to one of them](/img/diagrams/183-splitting-a-connector.drawio.png)

Small systems get one connector. Large ones are divided by domain (`cnx-erp-sales`, `cnx-erp-stock`, `cnx-erp-finance`), with each object belonging to exactly one of them ([A3](/principles/a-separation-of-responsibilities)). Capacity is shared too, and the owner of the system splits it between its connectors as quotas.

On the objects it owns, a connector exposes business operations (read a customer, create an order, publish a price change) and never the tables, screens or internal services behind them. That pays off on the day the system is replaced, when connectors are rewritten and operations stay as they were ([replacing the ERP](/case-studies/erp-replacement)).

Splitting a connector is warranted once one of its domains must be delivered, scaled or protected separately, and it usually happens gradually. First a single `cnx-erp` serves the early flows. Then sales and finance both start delivering changes to it every week, or the billing close begins to threaten order capture, and it is split into `cnx-erp-sales` and `cnx-erp-finance`. Objects move one by one, consumers follow, and the old connector is retired when no traffic reaches it any more.

## Signs of a wrong boundary

![A new consumer subscribes; it never gets a connector of its own](/img/diagrams/184-division-by-consumer.drawio.png)

| Symptom | Likely cause | Correction |
|---|---|---|
| Every change of a partner format touches a business flow | The flow reads the external format | Move the translation into the entry of the partner ([A1](/principles/a-separation-of-responsibilities)) |
| Two teams modify the same connector every week and block each other | The connector covers several domains of a large system | Split it by domain, each object in one connector |
| A new consumer of items asks for a new connector | Division by consumer | Serve it from the existing stream of item events ([reference data by events](/patterns/reference-data-by-events)) |
| A flow is named after two systems | Division by pair of systems | Rename it after the process it carries, or split it per process |
| Two entries read the same file | Division by business need | One entry translates the file and publishes; each need subscribes ([A2](/principles/a-separation-of-responsibilities)) |
| A flow calls another flow to reuse its logic | Shared logic placed in the wrong component | Share it as a library, or trigger the other flow by an event |

## The test of a correct division

The test says that, in a correct division, a typical change touches one component only.

| Change | What changes |
|---|---|
| A partner changes its format | Its entry only |
| A new partner joins with a standard format | A profile in an existing entry, no code |
| The ERP is upgraded | Its connectors only |
| A business rule changes | The business flow concerned only |
| A new consumer needs reference data | Nothing, since it subscribes to the existing stream, with an approved access |
| A system is replaced | Its connectors, rewritten behind the same contracts |

Touching two components is sometimes legitimate, for instance when a new business capability needs both a new operation on a connector and a new step in a flow. What matters is the typical change. If it keeps touching several components, review the boundaries.

## Ownership follows the boundary

![The owner is the team that answers for the reason a component changes](/img/diagrams/185-ownership-follows-the-boundary.drawio.png)

By the same logic, whoever is best placed to answer for the reason a component changes owns it. Partner entries go to the partner relations team, which knows when and why formats change. Flows belong to their domain, with a business owner who decides the rules and a technical owner who answers for the component. Connectors go to the team that knows the system, since it knows its limits and hears first of any change. Owners decide; consumers are consulted ([A4](/principles/a-separation-of-responsibilities)).

## See also

- [A · Separation of responsibilities](/principles/a-separation-of-responsibilities)
- [Single access point to a core system](/patterns/single-access-to-a-core-system)
- [Onboarding a new carrier](/case-studies/onboarding-a-carrier)
- [Lifecycle of components and contracts](/model/lifecycle-of-components-and-contracts)
