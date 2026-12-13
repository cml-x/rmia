---
title: Reference Data Distributed by Events
sidebar_position: 3
description: "Distribute items, prices and customers as complete events, so each consumer keeps a local copy instead of reading the master system at every use."
keywords: ["integration patterns", "enterprise integration patterns", "event-driven architecture", "Apache Camel"]
image: /img/previews/patterns.png
---

Several flows need the same reference data, such as items, prices, customers and stores. Rather than letting each of them read the master system, the master publishes every change as a complete fact and each flow keeps its own copy. Load on the master stops growing with the number of consumers. And when the master goes down, consumers carry on.

![Reference data from one producer, as complete events, with a local copy per consumer](/img/diagrams/11-reference-data-by-events.drawio.png)

## Context

![Without the pattern, the load on the master grows with each consumer](/img/diagrams/227-reference-data-context.drawio.png)

Items and their prices are wanted by the web shop, the warehouse and reporting alike. If each one reads the ERP, every new consumer adds load there, and all of them depend on its availability. Worse, the consumers pick the timing (the web shop at every page view, reporting in a heavy nightly query, a new mobile application at a peak nobody planned).

Events suit reference data well. Changes are rare compared with reads. Each change has a single source. Most consumers can live with a copy a few seconds behind.

## Forces

- The master system must stay the only source of truth ([B4](/principles/b-contracts-and-data)).
- Consumers want fast reads and do not want to depend on the availability of the master.
- A notification that only says "item changed" sends every subscriber back to the master, which brings back the load the pattern was meant to remove.
- Two changes of the same item must be applied in the order they happened.
- A new consumer needs the current state of every item, not only the changes from now on.
- A copy that drifts from the master produces errors no one reports.

## Solution

1. The **connector** of the master system detects each change of the object, by capturing changes or by polling with a resume point (see [change capture at the connector](/patterns/change-capture-at-the-connector)), and publishes an event that carries the **complete state** of the object in the published language of the domain.
2. The event is **keyed** by the business identifier of the object (the item code), so that two successive changes of the same object are processed in order.
3. Each **consumer** keeps a local copy, fed only by these events, and reads it instead of calling the master. It never modifies the copy for its own purposes.
4. A **new consumer** initializes its copy from a compacted stream, which keeps the latest event of each key, or from an initial extraction, then follows the events.
5. A periodic **reconciliation** compares the master with the copies that matter and raises an alert above a threshold.

## Walking through it

![One change of item 40231 reaches every copy, and no consumer calls the ERP](/img/diagrams/228-reference-data-sequence.drawio.png)

1. A buyer changes the price and the description of item 40231 in the ERP.
2. `cnx-erp` detects the change, reads the complete item, translates it into the published language of the catalog domain and publishes it on `erp.item.changed` with the key `40231`.
3. `catalog-flow` receives the event and replaces its copy of item 40231 with the new state. It does not compute a difference, because the event is the item.
4. `logistics-flow` receives the same event and updates the dimensions and the weight it uses for preparation. It ignores the price.
5. Reporting, newly connected, read the compacted topic from the start last week and has been following the events since.
6. At night, the reconciliation compares item codes, prices and a fingerprint of each item between the ERP and the copy of the web shop. Above 0.1 % of differences (an illustrative threshold), it alerts the owner of the copy.

## Complete state or notification

![What the event carries decides what consumers must do](/img/diagrams/229-complete-state-or-notification.drawio.png)

What does an event carry? That choice decides most of the pattern's value ([C3](/principles/c-circulation)).

| Event carries | Consequence for consumers |
|---|---|
| Only the identifier ("item 40231 changed") | Each consumer calls the master to know what changed; the load returns, and the master must be available |
| The changed fields only | Each consumer must hold the previous state to apply the change; a lost event corrupts the copy until the next change of that item |
| The complete state of the object | Each event is enough on its own; a lost event is repaired by the next one; a replay rebuilds a copy |

Complete events weigh more, though rarely enough to matter. An item, a customer or a price list line stays far below the 1 MB Kafka accepts by default. Very large objects are the exception. For a catalog with thousands of variants, the event carries one reasonable unit (a product with its variants) and never a whole file.

## Variants

![Three variants of the same stream](/img/diagrams/230-reference-data-variants.drawio.png)

| Variant | When | What changes |
|---|---|---|
| Shared read model | Many small consumers need the same copy | One flow keeps the copy and offers it to the others through its contract; the copy has an owner |
| Filtered stream | A consumer needs a subset (items of one store) | The consumer filters on receipt; the producer does not publish one stream per consumer |
| Effective date | A change applies at a future date | The event carries the date; a flow activates it at that time; see [ERP prices with an effective date](/case-studies/erp-prices-with-an-effective-date) |

## Failure modes

![A consumer that was down resumes from its last position](/img/diagrams/231-reference-data-outage.drawio.png)

| What fails | What the pattern does | What a reviewer checks |
|---|---|---|
| A consumer is down for hours | It resumes from its last position when it comes back | The retention of the stream exceeds the longest outage the consumer must survive |
| An event is lost or rejected | The next change of the object repairs the copy; the reconciliation finds what stays wrong | Rejected events go to an error queue with an owner |
| Events of the same item arrive out of order | Ordering per key keeps them in sequence | The event key is the business identifier |
| A consumer writes into its copy | The copy diverges, and the master no longer decides | Copies are written only by the event consumer |
| The connector republishes its own write | A loop between two systems | The connector ignores changes it made itself ([C5](/principles/c-circulation)) |

## Principles applied

| Principle | How |
|---|---|
| [B4](/principles/b-contracts-and-data) | One producer per object; copies are derived, never modified locally |
| [C2](/principles/c-circulation) | Reference data circulates as events |
| [C3](/principles/c-circulation) | Events carry the complete state of the object |
| [C5](/principles/c-circulation) | The connector does not republish a change it made itself |
| [E6](/principles/e-reliability) | Reconciliation measures the gaps between master and copies |
| [D1](/principles/d-triggering) | The data change is owned by the connector of the master |

## Consequences

Master load no longer depends on how many consumers there are. Serving a new one takes no development on the master's side, only a read access to `erp.item.changed`. Consumers read locally, at the speed of their own storage, and keep working while the master is down.

In exchange, consistency turns eventual, and a copy may briefly lag. Each consumer now stores data it never held and has to run that storage. Reconciliation is extra work a direct read never needed. For processes that cannot tolerate the gap, see Q2 in [Limits, trade-offs and open questions](/model/limits-and-open-questions).

## When not to use it

- The decision needs the value at this instant and a stale value costs money, such as a stock level for the last unit of a rare item. Read it synchronously through the connector, or reserve it.
- The data is read once, by one consumer, at a known time. An extraction may be simpler.
- The data changes more often than it is read, such as a sensor value. A stream of measurements is a different problem.

## How to verify

- Every reference object has exactly one producing connector in the catalog.
- The schema of the event contains the complete object, and a test rebuilds a copy from the stream alone.
- No consumer of the object holds a read access to the master system for that object.
- Each critical copy has its reconciliation, its threshold and an owner who receives the alert.
- The retention of the stream is declared and is longer than the recovery time of every consumer.

## Related patterns

![How this pattern connects to the others](/img/diagrams/232-reference-data-related.drawio.png)

Martin Fowler calls the approach Event-Carried State Transfer, as opposed to Event Notification, in his article *What do you mean by "Event-Driven"?* (2017). The producer side is described in [change capture at the connector](/patterns/change-capture-at-the-connector); a single request that needs the freshest value follows [synchronous request through an entry](/patterns/request-through-an-entry).

## Example

`cnx-erp` publishes the full item on `erp.item.changed`. Reporting finds the topic in the catalog and asks for read access; the ERP team approves without writing a line of code. Once every consumer has moved, the old direct reads of the ERP are switched off.

The case is told in [shared item master](/case-studies/shared-item-master); [event bus with Apache Kafka](/reference-implementation/event-bus) shows the compacted topic and its access rights.

## See also

- [Change capture at the connector](/patterns/change-capture-at-the-connector)
- [B · Contracts and data](/principles/b-contracts-and-data)
- [C · Circulation](/principles/c-circulation)
