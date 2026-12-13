---
title: Synchronous Request Through an Entry
sidebar_position: 2
description: "A synchronous answer through an entry, a business flow and a connector, with decreasing timeouts, one level of retries and idempotent writes."
keywords: ["integration patterns", "enterprise integration patterns", "event-driven architecture", "Apache Camel"]
image: /img/previews/patterns.png
---

Sometimes a caller needs the answer now (the stock available when a customer orders, the price at that moment, proof that the order exists). Such a request crosses an entry, a business flow and a connector, in that order, and each step shields the system at the end.

In a model that prefers events, this is the synchronous exception. Done carelessly, it is also where most incidents of an integration estate begin.

![A synchronous request with one direction, decreasing timeouts and one level of retries](/img/diagrams/10-request-through-an-entry.drawio.png)

## Context

![Without the pattern, every caller reaches the system its own way](/img/diagrams/220-request-context.drawio.png)

Events should carry most exchanges ([C2](/principles/c-circulation)). Not all, though. Sometimes the caller cannot go on without the answer; sometimes a write has to be confirmed before the caller tells its own user it happened. Press "order" and you expect to know whether the order exists. A call centre agent checking a delivery date will not wait for tonight's batch.

Legitimate, yes, and also the most expensive exchanges in the estate. Each ties the caller's availability to that of every component behind it. Each loads a system of record at a moment someone else chose.

## Forces

- The caller waits, so every hop adds to its delay, and a slow system makes every caller slow.
- A system called synchronously by many consumers can be overloaded by their peaks, which it does not control.
- A write that is retried after a timeout may be applied twice, because the first attempt often succeeded and only its answer was lost.
- Retries configured at several levels multiply each other. Three attempts at the connector and three at the mesh make nine calls to a system that is already slow.
- Timeouts set independently at each hop let an outer component give up while an inner one is still working, so work is done and then thrown away.
- An answer must be traceable from the caller to the system, or no one can tell where the seconds went.

![Retries at two levels multiply; at one level they are counted](/img/diagrams/222-retries-at-one-level.drawio.png)

## Solution

1. The **entry** receives the request, validates it, gives it a correlation identifier and translates it into the published language of the domain. It rejects what is invalid to the caller, with the reason, before any other component is involved.
2. The **business flow** applies the rule of the process and calls the connectors it needs. It never calls another flow synchronously, and it never reaches a system directly.
3. The **connector** calls the system, translates the answer back, and enforces what protects the system: a quota per caller, a maximum delay, a cache for data that changes rarely, and the only level of retries.
4. Timeouts **decrease** from the entry to the connector, so that each hop gives up after the hop behind it, never before.
5. Every write carries an **idempotency key** chosen by the business (the order number of the web shop, the customer and the period), checked by the connector before it writes.
6. Once the write is confirmed, the flow **publishes the fact** as an event, and everything that does not need to happen before the answer follows from that event.

| Concern | Where it is handled |
|---|---|
| The contract of the operation | The connector, in its published contract |
| Who may call which operation | Declared permissions on the side of the connector |
| Maximum delay | Each hop, with delays that decrease from the entry to the connector |
| Retries | One level only, usually the connector |
| Quota per caller | The connector |
| Duplicate writes | An idempotency key carried by the request, checked by the connector |
| Data that changes rarely | A cache in the connector, with a declared lifetime |
| Traceability | The correlation identifier set by the entry, logged by every hop |

## Walking through it

![On a web order, timeouts decrease from the caller to the system](/img/diagrams/221-request-sequence.drawio.png)

Take a web order. The figures are illustrative; each organization sets its own.

1. The web shop calls `web-api` with a basket and gives up after 4 seconds. The entry checks the basket against its schema, sets the correlation identifier, and calls the route `flow.sales.order.create` of `sales-flow` with a timeout of 3 seconds.
2. `sales-flow` checks the rules of the process, namely that the customer may order and that the items are sold on this channel. It calls `cnx-erp` to read the stock, then to create the order, each call with a timeout of 2 seconds. The order number of the web shop travels as the idempotency key.
3. `cnx-erp` checks the quota of `sales-flow`, calls the ERP with a timeout of 1.5 seconds and, on a technical error, retries once. If the order number has already been written, it returns the order that exists instead of writing it again.
4. `sales-flow` publishes `sales.order.created` and answers the entry, which answers the web shop. Preparation in the warehouse, the confirmation e-mail and reporting follow from the event, at their own pace.

Three hops before the system, never more. With the depth fixed, the worst delay follows from the timeouts alone.

## Variants

| Variant | When | What changes |
|---|---|---|
| Read only | A price, a stock level, a delivery date | No idempotency key; a cache in the connector when the data allows it, with a lifetime declared in the contract |
| Read from a local copy | The same reference data is read many times | The flow reads its copy fed by events, and the connector is no longer called; see [reference data distributed by events](/patterns/reference-data-by-events) |
| Accepted, then confirmed | The system takes longer than the caller can wait | The entry answers "accepted" with a reference, and the result is published later; see [command and event pair](/patterns/command-event-pair) |
| Partner request | The caller is outside the organization | Same chain, with authentication, quotas and versioning at the API gateway in front of the entry |

## Failure modes

![After a lost answer to a write, the retry finds the key and writes nothing](/img/diagrams/223-request-lost-answer.drawio.png)

| What fails | What the pattern does | What a reviewer checks |
|---|---|---|
| The system is slow | The connector times out first, retries once, then answers an error the flow can handle | Timeouts decrease along the chain; retries exist at one level only |
| The answer to a write is lost | The caller retries; the connector recognizes the idempotency key and returns the existing result | Every write operation of the contract names its idempotency key |
| A caller sends a peak | The quota of that caller is reached; others are served | Quotas are declared per caller in the connector |
| The request is invalid | The entry rejects it with the reason, and nothing behind it is called | The entry validates against the published schema |
| The event cannot be published | The write is confirmed but the fact is not announced | The flow publishes from a record kept with the write, or a reconciliation finds the gap |

Watch the last line. A flow that writes, then publishes, can crash in between. Two remedies close the gap. One keeps the event in the same transaction as the write and publishes it afterwards (the transactional outbox), the other runs a [reconciliation](/principles/e-reliability) that compares orders with `sales.order.created` events.

## Principles applied

| Principle | How |
|---|---|
| [C1](/principles/c-circulation) | Calls go entry → flow → connector → system and never back |
| [C2](/principles/c-circulation) | The synchronous dependency is justified in the catalog |
| [A3](/principles/a-separation-of-responsibilities) | The system is reached through its connector only |
| [E1](/principles/e-reliability) | A write is never retried without an idempotency key |
| [E4](/principles/e-reliability) | The entry rejects invalid input, the connector retries technical failures |
| [F3](/principles/f-governance) | The correlation identifier follows the request to the system |

## Consequences

Since the depth is fixed, the delay of the chain can be computed. Whoever calls, the system stays protected, because quotas, retries and caches live in one place (the connector). And a duplicate write after a lost answer does no harm.

None of this is free. For as long as the exchange stays synchronous, the caller depends on the system being up. Every hop adds a few milliseconds and one more component to run. Idempotency keys have to be stored and checked somewhere, in the system itself or in its connector.

One warning sign deserves a reflex. When the same reference data is read synchronously over and over, that exchange belongs in [reference data distributed by events](/patterns/reference-data-by-events).

## When not to use it

![Is a synchronous request the right exchange?](/img/diagrams/224-request-when-not.drawio.png)

- When the caller can go on without the answer, publish an event instead.
- The operation takes longer than a caller can reasonably wait, a few seconds at most. Use a [command and event pair](/patterns/command-event-pair).
- If the same data is read again and again by many consumers, distribute it as events and let each keep a copy.
- Two flows need to talk. They exchange events through the bus, never synchronous calls.

## How to verify

- The catalog lists every synchronous dependency with its justification and its timeout.
- For each chain, the timeouts read from the configuration decrease from the entry to the connector.
- The number of effective attempts on each path, computed from every configured retry, equals the number the connector owner expects.
- Every write in a connector contract names its idempotency key, and a test replays a write and checks that nothing is created twice.
- A trace of a real request shows the same correlation identifier at each hop.

## Related patterns

![How this pattern connects to the others](/img/diagrams/225-request-related.drawio.png)

Hohpe and Woolf describe the exchange itself as Request-Reply, and the identifier that links the parts as Correlation Identifier, in *Enterprise Integration Patterns* (2003). The duplicate check on writes is their Idempotent Receiver. Placing the event in the same transaction as the write is commonly called the Transactional Outbox.

## Example

In the case study, `web-api` validates the basket; `sales-flow` reads the stock, creates the order through `cnx-erp` with an idempotency key, publishes `sales.order.created` and answers the customer. The warehouse prepares the parcel later, from the event, at its own pace.

[Web order capture](/case-studies/web-order-capture) tells the whole case. The [API gateway](/reference-implementation/api-gateway) and [service mesh](/reference-implementation/service-mesh) pages show one way to set the timeouts and permissions.

## See also

- [C · Circulation](/principles/c-circulation)
- [E · Reliability](/principles/e-reliability)
- [Single access point to a core system](/patterns/single-access-to-a-core-system)
