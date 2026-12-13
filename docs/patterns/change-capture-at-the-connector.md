---
title: Change Capture at the Connector
sidebar_position: 7
description: "Turn changes inside a system into events at its connector, by log-based capture or polling with a resume point, without republishing its own writes."
keywords: ["integration patterns", "enterprise integration patterns", "event-driven architecture", "Apache Camel"]
image: /img/previews/patterns.png
---

Something changes inside a system, such as a price entered, an item created or a customer who moves. The connector of that system detects the change and publishes it as an event. It is the only component that watches the system, it publishes the complete state of what changed, and it never republishes a change it caused itself.

![Change capture at the connector with one reader, a resume point, an own-write filter and complete events](/img/diagrams/15-change-capture.drawio.png)

## Context

![Without the pattern, a change inside the system reaches no one](/img/diagrams/255-change-capture-context.drawio.png)

A naive layered model has connectors that only answer calls. Yet a large share of what happens in an organization starts inside a system. A buyer enters a price in the ERP, a warehouse operator corrects a stock level in the WMS, a customer service agent changes an address in the CRM. Nobody calls an integration component when this happens. Someone has to notice it.

To produce events, a connector must also watch its system. It then becomes a trigger ([D1](/principles/d-triggering)), and that trigger needs an owner and rules like any other: one execution per change, an alert when it stops, a declaration in the catalog.

## Forces

- Only the connector may reach the system. A flow that polls the system tables breaks [A3](/principles/a-separation-of-responsibilities) and couples the flow to the internal structure of the system.
- Polling misses changes or reads them twice when it has no resume point. A resume point kept in memory is lost at the first restart.
- Several instances of the connector, started for availability, each read the same changes unless one of them is designated as the reader.
- A change written by the connector on behalf of a flow, then detected and republished, starts a loop ([C5](/principles/c-circulation)).
- An event that only says "item 4711 changed" sends every consumer back to the system to read the item, which defeats the purpose.
- A detection that silently stops looks exactly like a quiet period.

## Solution

1. The **connector** detects changes through the change log of the system when it has one, or by polling with a persisted resume point (a timestamp, a sequence number, a log position).
2. One reader processes the changes, whatever the number of instances of the connector. The resume point is saved only after the event is published, so that a crash between the two leads to a change read again, never to a change lost.
3. The connector translates each change into the published language of the domain and publishes it as a complete fact, keyed by the business identifier of the object.
4. Each write made by the connector carries the identifier of the chain that caused it. When the connector detects that write, it recognizes it as its own and does not republish it.
5. An absence alert fires when no change has been detected over a period during which there always are some.
6. The trigger is declared in the catalog with its owner, its source (change log or polling and its interval) and the topics it feeds.

When a hosted service pushes notifications instead of being watched, receiving them also belongs to its connector (see Q7 in [Limits, trade-offs and open questions](/model/limits-and-open-questions)).

## Walking through it

![At 10:02 a person changes item 4711, and the change is detected, checked and published once](/img/diagrams/256-change-capture-sequence.drawio.png)

A buyer changes the description of item 4711 in the ERP at 10:02.

1. The ERP writes the change to its tables and, if it keeps one, to its change log.
2. The change reader of `cnx-erp`, the only active instance, reads the entry at 10:02:03. Its resume point still points to the previous change.
3. The own-write filter looks for a chain identifier written by `cnx-erp` on this row. There is none. The change came from a person, so it passes.
4. The translation reads the complete item (description, unit, family, status) and builds the item in the published language of the catalog domain.
5. The connector publishes the item on `erp.item.changed`, keyed by `4711`. Once the bus has acknowledged it, the resume point moves past the change.
6. `catalog-flow` and `pricing-flow` each update their local copy of the item. Neither of them calls the ERP.

At 10:05, `sales-flow` asks `cnx-erp` to create an order. The ERP updates the reserved quantity of item 4711. The change reader sees that write, finds the chain identifier of the order on it, and drops it. Had it published the write, the stock flow would have reacted to a change it already knew about.

![10:05, the connector sees its own write and does not publish it](/img/diagrams/257-change-capture-own-write.drawio.png)

## Variants

![Four ways to find the changes, each with its limit](/img/diagrams/258-change-capture-variants.drawio.png)

| Variant | How changes are found | Strengths | Limits |
|---|---|---|---|
| Log-based capture | Reads the transaction log or change table of the database | Sees every change, in order, including deletions; no load on business tables | Needs access to the log and its retention; tied to the database version |
| Polling with a resume point | Queries the rows modified since the last resume point | Works with any system that keeps a modification date or a sequence | Misses deletions unless they are soft; misses intermediate states between two polls |
| Notifications from the system | The system calls the connector when something changes (webhooks, a vendor event API) | No polling; close to real time | The connector must still check completeness, since notifications can be lost; see Q7 |
| Outbox written by the system | The application writes the event in a table in the same transaction as the change | No change is published that was not committed, and none is lost | Only possible when the system's code can be modified |

Polling is often the only possible variant with a packaged ERP. Its interval is a technical frequency, decided by the connector, and the business never depends on it. A price that must apply at midnight is a wait in the business flow ([wait with an owner and a deadline](/patterns/wait-with-a-deadline)), whatever the interval of polling.

## Failure modes

![After a restart in the middle of a batch, changes are read again, published again and ignored by consumers](/img/diagrams/259-change-capture-restart.drawio.png)

| What fails | What the pattern does | What a reviewer checks |
|---|---|---|
| The connector restarts in the middle of a batch | The resume point was saved after publication; the batch is read again and consumers ignore duplicates | Resume point persisted outside the process; consumers idempotent ([E1](/principles/e-reliability)) |
| Two instances read the changes | Only one instance holds the reader role | Single-reader mechanism tested with several instances ([D4](/principles/d-triggering)) |
| The change log is purged before it is read | The gap is detected and a full reconciliation runs | Log retention longer than the longest expected outage; alert on a resume point older than the log |
| The connector republishes its own write | The own-write filter drops it | Writes carry the chain identifier; a test writes through the connector and checks that nothing is published |
| Detection stops without error | The absence alert fires | Absence window declared with the trigger ([D3](/principles/d-triggering)) |
| The event carries only the identifier | Not allowed, since events carry the complete state | Contract of the topic reviewed against [C3](/principles/c-circulation) |

## Principles applied

| Principle | How |
|---|---|
| [D1](/principles/d-triggering) | The data change belongs to the connector of the system |
| [A3](/principles/a-separation-of-responsibilities) | No other component watches the system |
| [C3](/principles/c-circulation) | The event carries the complete state |
| [C5](/principles/c-circulation) | The connector does not republish its own writes |
| [D4](/principles/d-triggering) | One reader, whatever the number of instances |
| [D3](/principles/d-triggering) | An alert on an unusual silence |
| [B4](/principles/b-contracts-and-data) | The system stays the source of truth; consumers hold derived copies |

## Consequences

Business flows learn about changes without calling the system, and the load on the system no longer grows with the number of consumers. The connector carries the technical knowledge of the system, its change log or its tables, and that knowledge stays in one place when the system is upgraded or replaced. A new ERP version changes the reader, and the topic does not change.

The costs are real. Log-based capture needs privileges on the database that its owner may be reluctant to grant, and it ties the connector to the version of the database. Polling adds load on the system and loses intermediate states. Building the complete state may need extra reads, which the connector must keep within the quota of the system. Consumers see the change after a delay, which is acceptable for reference data and is discussed in Q2 of [Limits, trade-offs and open questions](/model/limits-and-open-questions) for the cases where it is not.

## When not to use it

- When the flow needs the current value at a precise moment to take a decision, such as the available stock when an order is confirmed. That is a synchronous read through the connector ([synchronous request through an entry](/patterns/request-through-an-entry)).
- When the system already publishes complete business events of good quality. The connector then subscribes to them and translates them, without watching tables.
- When a single consumer reads the object once a day in bulk. A scheduled extraction is simpler ([scheduled run with a single execution](/patterns/scheduled-run-with-single-execution)), until a second consumer appears.

## How to verify

- In the catalog, each topic fed by change capture names its connector, its source and its absence window.
- A test writes through the connector and checks that no event is published for that write.
- A test stops the connector during a batch, restarts it with two instances, and checks that every change is published at least once and processed once by consumers.
- The age of the resume point is a metric, with an alert threshold below the retention of the change log.
- No component other than the connector holds credentials on the system's database ([F4](/principles/f-governance) observed map).

## Related patterns

![How this pattern connects to the others](/img/diagrams/260-change-capture-related.drawio.png)

The general technique is known as Change Data Capture. When the source application can be modified, the Transactional Outbox writes the event in the same transaction as the change and is often more reliable than reading tables. In the vocabulary of Enterprise Integration Patterns (Hohpe and Woolf), the connector here acts as a Channel Adapter that turns the system's changes into messages on a channel. RMIA adds three constraints that the literature leaves open: one owner for the capture, complete facts, and the filtering of the connector's own writes.

## Example

Buyers enter in the ERP a price valid from the first of next month. The ERP connector detects the entry and publishes "price planned" with the item, the price and the effective date. The pricing flow records it as a wait. See [ERP prices with an effective date](/case-studies/erp-prices-with-an-effective-date). The [event bus](/reference-implementation/event-bus) and [system connectors](/reference-implementation/camel-connectors) pages of the reference implementation show one way to build the reader and its topics.

## See also

- [Reference data distributed by events](/patterns/reference-data-by-events)
- [Wait with an owner and a deadline](/patterns/wait-with-a-deadline)
- [C · Circulation](/principles/c-circulation)
