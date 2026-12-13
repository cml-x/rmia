---
title: "Separation of Responsibilities in Integration (Principles A1 to A4)"
sidebar_label: "A · Separation of Responsibilities"
sidebar_position: 1
description: "Principles A1 to A4 separate translation from decision, give each format one translator and each system object one access point, and name an owner for everything."
keywords: ["integration principles", "integration architecture", "integration governance", "event-driven architecture"]
image: /img/previews/principles.png
---

Four principles assign each responsibility to one role and one owner. They are what makes a partner or a system replaceable, and they are the first ones an estate loses under delivery pressure, because each shortcut they forbid saves a few days and the cost appears years later, when a system has to be replaced or a partner changes its format.

![The four principles of family A, where adapters translate, the flow decides, each system has one access and everything has an owner](/img/diagrams/100-a-family-overview.drawio.png)

| Id | Principle | Level |
|---|---|---|
| A1 | Separate translation from decision | must |
| A2 | A single point of translation per format | must |
| A3 | A single access point per object of a system | must |
| A4 | Explicit ownership | must |

The family rests on one observation. In an integration estate, two kinds of change happen at very different rhythms and for different reasons. Formats change when a partner, a system or a standard changes; business rules change when the organization changes how it works. When both live in the same code, every change of one risks breaking the other, and no team can own the result. The principles below keep them apart, then make sure that each format, each system and each component has exactly one place and one owner.

## A1 · Separate translation from decision

**Level: must.** Adapters translate without deciding; the business flow decides without translating an external format.

![Yam's load arrives round at the entry gate, crosses the estate as the same blue square, and changes shape again at the connector gate](/img/illustrations/two-translations.svg)

![The entry and the connector translate, the business flow decides and never reads an external format](/img/diagrams/101-a1-translation-and-decision.drawio.png)

### Why

An entry or a connector knows a format, such as the EDI segments of a distributor, the tables of the ERP or the JSON of a web shop. A business flow knows rules, which say when an order is accepted, which price applies and what to do when the stock is short. If a connector holds a rule, changing the rule means changing the connector, whose owner is the team of the system, and that team neither knows nor owns the rule. If a flow reads a field in the format of the ERP, replacing the ERP means rewriting the flow, which had nothing to do with the ERP.

Keeping the two apart is what lets a partner be replaced by writing one entry, and a system by rewriting its connectors. The [ERP replacement](/case-studies/erp-replacement) case shows the gain at its largest.

### What it looks like

| Conforms | Does not conform |
|---|---|
| The ERP connector publishes every planned price with its effective date; the pricing flow decides which one applies today | The ERP connector publishes only "the prices of the day", having chosen them itself |
| The EDI entry turns a segment into an `Order` of the sales domain; the flow checks the order | The flow reads the EDI segment to find the quantity |
| The connector maps the status codes of the ERP to the statuses of the published language | The flow tests whether `status == "Z4"` because that is how the ERP marks a blocked order |
| The connector retries a timeout of the ERP | The connector cancels an order because billing failed |

### What goes wrong without it

A distributor changes the version of its EDI format. In an estate where three flows read EDI segments directly, the change touches three flows owned by three teams, each of which must test business behavior that has not changed. With A1, the change touches the entry alone, and the flows do not notice it.

### Hard cases

- Unit conversion, rounding and filtering sit on the border. A conversion from pounds to kilograms that the format imposes is translation. A rounding rule that finance may want to change is a decision. The test is the question asked in the verification below; [Q3](/model/limits-and-open-questions) records the cases where it is not enough.
- Default values are decisions in disguise. "When the partner sends no delivery date, take today plus three days" is a business rule, even when it looks like filling a missing field.
- Translating between two published languages, the language of sales into the language of logistics, is allowed in a flow. A1 concerns external formats only ([B2](/principles/b-contracts-and-data)).

### How to verify

- No external format, schema or code list is known to a flow. A review of the flow's dependencies shows none.
- For any rule located in an adapter, ask whether a business person could want to change it. If so, it belongs to the flow.
- The connectors expose operations named after the published language, never after the internal functions of the system.

## A2 · A single point of translation per format

**Level: must.** Each external format, whether sent by an emitter or expected by a system, is translated in one component.

![One entry translates the distributor's format; a second consumer subscribes instead of parsing the file again](/img/diagrams/102-a2-one-translator-per-format.drawio.png)

### Why

Two translations of the same format always end up diverging. One team fixes the handling of an optional field; the other does not know about it. One team updates to the new version of the partner's format; the other is still on the old one. From then on, the same file means two different things depending on who reads it, and no test catches it, because each translation is consistent with itself.

A single point of translation also gives the partner a single counterpart. When the distributor changes its format, the organization knows which component and which team must follow.

### What it looks like

| Conforms | Does not conform |
|---|---|
| One EDI entry reads the files of the distributor and publishes orders and acknowledgments | The sales flow reads the orders file and the finance flow reads it again to forecast revenue |
| A second consumer of the partner's data subscribes to the events the entry publishes | The second consumer writes its own parser "because it only needs two fields" |
| A new carrier with a standard format becomes a new profile of the existing entry | Each carrier gets its own copy of the same translation code |

### What goes wrong without it

Finance reads the distributor's files on its own to forecast revenue. When the distributor adds a discount line type, the sales entry is updated and finance is not. For six weeks, the forecast overstates revenue by the amount of the discounts, and the gap is noticed at the quarterly close.

### Hard cases

- A format can be split by direction. The incoming orders and the outgoing order responses of the same distributor are two formats with two translators, where the entry translates what comes in and the connector what goes out ([a partner that sends and receives](/patterns/partner-in-and-out)).
- A standard format shared by many partners (a version of EDIFACT, a common XML schema) is translated once, with a profile per partner for its variations. The variations do not justify a second translator.

### How to verify

- In the catalog, each format has exactly one translating component.
- Reading rights on a drop folder or a partner endpoint are granted to one component only.

## A3 · A single access point per object of a system

**Level: must.** Each object of a system (the order in the ERP, the stock in the WMS) is reached, for reading and for writing, through one connector only.

![Yam enters a walled system through its single gate; another path ends at the wall](/img/illustrations/one-door-per-system.svg)

![Flows reach the ERP through its connector only; reporting subscribes to events instead of reading the tables](/img/diagrams/103-a3-single-access-point.drawio.png)

### Why

A core system has a capacity, a security model and an owner. When it is reached by one connector per object, that connector concentrates what protects the system, namely the quotas granted to each caller, the single level of retries, the technical account and the knowledge of the system's errors. When it is reached from many places, each of those places has its own retries, its own account and its own idea of the load the system can take, and the owner of the system can no longer tell who does what.

A3 is also what makes a system replaceable at a known cost. If every access goes through its connectors, replacing the system means rewriting them. If some flows reach the database directly, the scope of the replacement is unknown until someone searches the code and the network logs.

### What it looks like

| Conforms | Does not conform |
|---|---|
| `cnx-erp` exposes "read stock" and "create order"; the sales flow is granted these two operations | The sales flow opens a connection to the ERP database to read the stock faster |
| One connector per object, possibly several connectors per system (`cnx-erp-sales`, `cnx-erp-finance`) | Two connectors that each expose the order of the ERP |
| Reporting consumes the events of the ERP connector | Reporting reads the ERP tables with an account borrowed from an old tool |

### What goes wrong without it

A team adds a direct read of the ERP database for a dashboard refreshed every minute. The query is heavy, and at the end of the month it slows down the closing. The ERP team sees the load without being able to say where it comes from, because the account used is shared. The [refused direct access](/case-studies/refused-direct-access) case shows the same request handled by the locks.

### Hard cases

- A large system can have several connectors, one per object or per domain. A3 forbids two access points to the same object, not several connectors to the same system.
- A cache in front of the system belongs to the connector, with a declared lifetime. A cache kept by a flow is a local copy and falls under [B4](/principles/b-contracts-and-data).
- Historical direct accesses cannot all be cut on day one. They are listed, given an owner and a removal date, and treated as derogations until then ([F6](/principles/f-governance)).

### How to verify

- Access control on the system side, where network paths and technical accounts accept the connector only.
- In the catalog, each object is attached to one connector.
- The observed map of calls ([F4](/principles/f-governance)) shows no access to the system that does not come from its connector.

## A4 · Explicit ownership

**Level: must.** Each component, contract, trigger and access has a named owner who decides; consumers are consulted, they do not decide.

![A component, a contract and a trigger, each with its named owner](/img/diagrams/104-a4-explicit-ownership.drawio.png)

### Why

An element without an owner can neither evolve nor be retired, since no one may approve a change and no one dares remove it. It accumulates, and the estate fills with connectors that "someone may still use". An element with several owners is worse, because each one changes it for its own needs and the changes collide.

Ownership also decides who answers a request. When a team needs read access to a stream, it asks the owner of the stream; when a consumer needs a new field, it asks the owner of the contract. Without a named owner, the request goes to a committee or to whoever answers first.

### What it looks like

| Conforms | Does not conform |
|---|---|
| The ERP team owns `cnx-erp`; the sales team asks it for an operation | A "shared" connector that each team modifies for its own needs |
| The sales team owns `sales.order.created` and approves who reads it | A topic created by a project that ended, with no one to approve access |
| The business owner of a flow receives business alerts; the technical owner receives technical ones | All alerts go to a shared mailbox |

### What goes wrong without it

A connector built for a project is kept after the project ends. Three teams add operations to it. When the system it reaches is upgraded, the connector breaks; no one knows which operations are still used, and the three teams each fix their part in a different way.

### Hard cases

- In a small organization, one team may hold several roles. The rule is that a name appears for each element, even when it is the same name everywhere.
- Ownership moves when a team is reorganized. The catalog is updated in the same change as the reorganization, otherwise elements fall back to having no owner.

### How to verify

- No empty owner field in the catalog.
- Every change to a component, a contract or an access is approved by its owner.
- An element whose owner has left the organization is reported.

## How the four principles work together

![A change of format, of business rule or of system each lands in one component](/img/diagrams/105-a-one-change-one-place.drawio.png)

| Pair | Relation |
|---|---|
| A1 and A2 | A1 says what an adapter does; A2 says there is only one adapter per format. Together, a change of format touches one component and no rule |
| A2 and A3 | A2 is the rule for formats that come in; A3 is the rule for systems that are reached. Both give one place and one owner to each external dependency |
| A3 and A4 | A single access point only protects a system if someone owns it and decides who may use it |
| A1 and [B2](/principles/b-contracts-and-data) | A flow translates between published languages, never from external formats |
| A3 and [C2](/principles/c-circulation) | Fewer synchronous reads of the system make its single access point lighter to carry |

The family has a cost, recorded as [Q1](/model/limits-and-open-questions). Every exchange goes through two translations, from the external format to the published language, then from the published language to the system. For a single consumer of a stable system, that cost is real. The model keeps the rule because estates rarely stay at a single consumer, and the cost of separating responsibilities later is much higher than the cost of separating them from the start.

## See also

- [Component boundaries per role](/model/component-boundaries)
- [Single access point to a core system](/patterns/single-access-to-a-core-system)
- [A partner that sends and receives](/patterns/partner-in-and-out)
- [Replacing the ERP](/case-studies/erp-replacement)
