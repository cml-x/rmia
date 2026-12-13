---
title: "Circulation of Data Between Components (Principles C1 to C5)"
sidebar_label: "C · Circulation"
sidebar_position: 3
description: "Principles C1 to C5 set the direction of synchronous calls, make events the default, require complete facts, move large files by reference and forbid event loops."
keywords: ["integration principles", "integration architecture", "integration governance", "event-driven architecture"]
image: /img/previews/principles.png
---

Five principles set how data moves between components: which calls are allowed, when a call is justified at all, and what an event or a large document carries. They keep the graph of dependencies readable, so that a failure stays where it starts and the delay of a chain can be calculated.

![The five principles of family C on one chain, with calls in one direction, events by default, documents by reference and no loop](/img/diagrams/115-c-family-overview.drawio.png)

| Id | Principle | Level |
|---|---|---|
| C1 | Synchronous calls follow one direction | must |
| C2 | Asynchronous by default | should |
| C3 | Publish complete facts | should |
| C4 | Large volumes travel by reference | must |
| C5 | No event loop | must |

Two modes of exchange coexist. A synchronous call holds the caller until the answer comes. It is simple to write and to read, and it couples the caller to the availability and the speed of everything behind it. An asynchronous exchange through events lets the producer go on without waiting, which decouples components in time and requires the consumer to handle facts that arrive later, twice or out of order. The principles of this family say where each mode belongs and how to keep each one from turning against the estate.

![The arcs allowed for synchronous calls, and the arcs forbidden](/img/diagrams/02-synchronous-direction.drawio.png)

## C1 · Synchronous calls follow one direction

**Level: must.** Synchronous calls follow a single direction: entry → business flow → connector → system. Forbidden as synchronous calls: connector → flow, flow → flow, entry → connector, connector → connector.

![The allowed synchronous calls of a chain, and the four forbidden ones in red](/img/diagrams/116-c1-allowed-and-forbidden-calls.drawio.png)

### Why

A synchronous call makes the caller depend on the callee for as long as the call lasts. When calls can go in any direction, the dependencies form a graph with cycles, in which a flow calls a connector that calls another flow that calls the first connector. A slowdown anywhere then spreads everywhere, timeouts trigger retries that add load where it hurts most, and no one can say what the total delay of a request will be.

With a single direction, the graph of synchronous dependencies has no cycle and a bounded depth of at most entry, flow, connector, system. The delay of a chain is the sum of known delays, and each level can give up before the level above it does, so that errors are handled instead of timing out at the top.

### What it looks like

| Allowed | Forbidden |
|---|---|
| The web entry calls the sales flow | The ERP connector calls the pricing flow to "enrich" its answer |
| The sales flow calls the ERP connector and the WMS connector | The sales flow calls the pricing flow to reuse its logic |
| The ERP connector calls the ERP | The web entry calls the ERP connector directly, skipping the flow |
| The sales flow publishes an event that the pricing flow consumes | The WMS connector calls the ERP connector to look up an item |

### What goes wrong without it

![A cycle of synchronous calls between two flows and a connector, with a slow ERP behind](/img/diagrams/121-c1-estate-waiting-on-itself.drawio.png)

The sales flow calls the pricing flow to get a price; the pricing flow calls the ERP connector; the ERP connector, to check a discount, calls the sales flow. Under load at the end of the month, the ERP slows down; the connector holds its threads; the pricing flow times out and retries; the sales flow holds threads waiting for pricing; and the connector's calls back into sales queue behind them. The estate is now waiting on itself.

### Hard cases

- A flow needs logic that another flow owns. It does not call that flow synchronously. Either the logic is published as facts (the pricing flow publishes active prices, the sales flow keeps a copy), or the request goes through an event and the answer comes back as another event.
- An entry that only routes to one connector, with no rule in between, looks like it does not need a flow. The flow is still there, even if it is thin, because it is where the rule will live when one appears, and it keeps the entry from knowing the system.
- Calls inside a component (between the classes or the routes of one flow) are not concerned. C1 governs calls between components.

### How to verify

- The declared call permissions allow these arcs only.
- The graph of observed calls shows no other arc ([F4](/principles/f-governance)).
- Delays decrease from the entry to the connector, so that the inner call gives up first.

## C2 · Asynchronous by default

**Level: should.** Reference data and exchanges between domains circulate as events. A synchronous call is justified only when the caller cannot go on without the answer.

![An exchange is synchronous only when the caller cannot go on without the answer](/img/diagrams/117-c2-synchronous-or-event.drawio.png)

### Why

Each synchronous dependency makes the availability of the caller depend on that of the callee. A domain that calls three other domains synchronously is available only when all four are. Events cut that chain. The producer publishes, the consumer processes when it can, and an outage of one side delays the exchange without stopping the other.

Events also take load off master systems. When ten consumers read the item master in the ERP for each order, the ERP carries the traffic of all ten. When the ERP connector publishes each change once and each consumer keeps a copy, the ERP carries one read per change.

### What it looks like

| Justified synchronous call | Should be asynchronous |
|---|---|
| The customer waits for the order confirmation, so the stock is checked and the order created synchronously | The warehouse preparation, which the customer does not wait for |
| A payment authorization the checkout cannot proceed without | The update of the loyalty points after the payment |
| A live stock read for a scarce item | The item description, read again for every order |

### What goes wrong without it

The sales flow calls the WMS synchronously to create the preparation before confirming the order. During a two-hour maintenance window of the WMS, no order can be taken on the web shop, although the customer would have been satisfied with a confirmation and a preparation two hours later. The [web order capture](/case-studies/web-order-capture) case shows the same chain with the warehouse moved behind an event.

### Hard cases

- Some processes need immediate consistency, such as a payment or the reservation of the last unit of a scarce item. They stay synchronous, and [Q2](/model/limits-and-open-questions) asks whether the model treats them explicitly enough.
- A synchronous read can be replaced by a copy only if the copy is fresh enough. For data that changes every second, a live read may be the only honest answer.
- Asynchronous exchanges accept that consumers are temporarily behind. [E6](/principles/e-reliability) measures how far behind they are.

### How to verify

- Each synchronous dependency carries its justification in the catalog, which says why the caller cannot go on without the answer.
- A repeated synchronous read of reference data is reported by the observed map of calls.

## C3 · Publish complete facts

**Level: should.** An event carries the useful state of the object (event-carried state transfer), and is more than a notification that sends every subscriber back to the source.

![A caravan of three Yams, each carrying a complete load, walks past consumers waiting at their own posts](/img/illustrations/caravan-of-events.svg)

![A complete event updates the copy of a subscriber; a bare notification sends every subscriber back to the source](/img/diagrams/118-c3-complete-fact-or-notification.drawio.png)

### Why

A bare notification, "item 4711 changed", tells each subscriber that something happened and nothing about what. Each subscriber then calls the source to find out. With ten subscribers, one change produces ten synchronous reads, which cancels what [C2](#c2--asynchronous-by-default) gains and puts the load back on the master system.

A complete fact lets each subscriber update its copy from the event alone. The source is read once, by its connector, when the change happens.

### What it looks like

| Complete fact | Bare notification |
|---|---|
| `erp.item.changed` with the item code, name, unit, price group and status | `erp.item.changed` with the item code only |
| `sales.order.created` with lines, quantities and delivery address | `sales.order.created` with the order number only |
| An event that carries the state after the change | An event that carries only the fields that changed, forcing consumers to rebuild the state |

### What goes wrong without it

The ERP connector publishes notifications with the item code only. At the start of each season, buyers update ten thousand items in an afternoon. Each of the eight consumers reads each item back from the ERP, and the ERP receives eighty thousand reads in a few hours, at the moment it is busiest.

### Hard cases

- Very large objects (a product with hundreds of images) are carried partially. The event holds the useful state and references the heavy parts, which consumers fetch only if they need them ([C4](#c4--large-volumes-travel-by-reference)).
- Sensitive fields may be left out of a widely read event and published in a separate stream with restricted access.
- "Useful state" is decided by the producer with its consumers. It is reviewed when the schema is published, and grows compatibly ([B3](/principles/b-contracts-and-data)).

### How to verify

- Event schemas are reviewed when they are published.
- The observed map shows no burst of reads from consumers right after events from the same source.

## C4 · Large volumes travel by reference

**Level: must.** A large batch is stored apart; the message carries only its reference and its fingerprint.

![The entry stores the file and publishes its reference and fingerprint; the flow fetches the file from the store](/img/diagrams/119-c4-large-volumes-by-reference.drawio.png)

### Why

An event bus is built for many small messages. A fifty-megabyte message slows down every consumer of the partition it sits in, and it is often rejected by size limits. A file split into thousands of messages loses its unity, so no one can tell whether all the lines arrived, or replay the file as it was received.

Stored apart, the file keeps its integrity. The message that announces it is small; its fingerprint proves that the file read is the file received; and the stored file can be replayed, audited and compared with what the partner says it sent.

### What it looks like

| Conforms | Does not conform |
|---|---|
| The entry stores the file, then publishes an event with its location and fingerprint | The file published as it is on the bus |
| The flow reads the stored file as a stream | The file split into one message per line with no way to know the end |
| The extraction of the ERP is written to storage, announced by an event | The extraction is returned as the response of a synchronous call |

### What goes wrong without it

A month of deliveries is published line by line on the bus. The billing flow consumes the lines and starts invoicing. Halfway through, it cannot tell whether the lines it has are all the lines of the month. When the run is restarted, there is no file to replay, only a stream that has moved on.

### Hard cases

- "Large" is set by the platform as a maximum message size. Below it, a document can travel in the message; above it, it travels by reference.
- The storage has a retention period that covers replay and audit needs, and the reference stays valid for that period.
- A reference must be readable by the consumers that receive it, and by them only. Access to the storage is granted like any other access.

### How to verify

- The platform enforces a maximum message size.
- Every document carries a fingerprint, and consumers check it.

## C5 · No event loop

**Level: must.** Processing an event must not, directly or through other components, trigger the same processing again on the same object when nothing has really changed.

![The connector publishes real changes and never the writes it made itself](/img/diagrams/120-c5-no-event-loop.drawio.png)

### Why

C1 removes synchronous cycles, and that is visible, because a cycle of calls fails fast. Events allow another kind of cycle, which fails slowly. A publishes a change, B applies it in the system of A, the connector of A detects that write and publishes it again, and B applies it again. Each turn is correct on its own. Together, they produce an endless stream of events that look legitimate, and the loop stays invisible until a queue or a system saturates.

### What it looks like

| Conforms | Does not conform |
|---|---|
| The connector recognizes writes it made itself and does not republish them | The connector publishes every change it sees, including its own |
| A consumer ignores an event whose content equals the state it already has | A consumer writes back an unchanged value, producing a new change |
| Each event carries the identifier of the chain that caused it | Events carry no origin, so a loop cannot be traced |

### What goes wrong without it

The CRM and the ERP both hold the customer address. A change in the CRM is applied to the ERP; the ERP connector captures the write and publishes it; the CRM connector applies it to the CRM; the CRM connector captures that write and publishes it. Each turn updates a timestamp, so the change is never seen as "unchanged". The bus carries millions of address events by morning.

### Hard cases

- Two systems that both hold the same data are already a warning, since [B4](/principles/b-contracts-and-data) wants one master. When both must be written, one of them is master and the other is a copy written by its connector, which does not publish writes it made.
- Timestamps and technical fields that change on every write must be ignored when comparing states.
- Loops can cross several domains and take hours per turn. Chain identifiers ([F3](/principles/f-governance)) make them visible.

### How to verify

- A connector does not republish a change it made itself.
- Each event carries the identifier of the chain that caused it; a chain identifier seen many times on the same object is reported.

## How the five principles work together

| Pair | Relation |
|---|---|
| C1 and C2 | C1 restricts where synchronous calls can go; C2 restricts how many there are |
| C2 and C3 | Asynchronous exchanges pay off only if events are complete enough to avoid reading back |
| C3 and C4 | An event carries the useful state; what is too large for that travels by reference |
| C2 and C5 | Events remove synchronous cycles and allow event loops; C5 closes that gap |
| C2 and [E6](/principles/e-reliability) | Asynchronous by default means consistent over time; E6 measures the gap |
| C1 and [E4](/principles/e-reliability) | A single direction makes it possible to put retries at one level |

The main tension of the family is between C2 and immediate consistency. Every process moved to events accepts a delay between the fact and its effect elsewhere. For most data, that delay is seconds and no one notices it. For a few processes it matters, and the model asks that they be named and kept synchronous rather than left to chance ([Q2](/model/limits-and-open-questions)).

## See also

- [Layered overview of the model](/model/layered-overview)
- [Synchronous request through an entry](/patterns/request-through-an-entry)
- [File ingestion by reference](/patterns/file-ingestion-by-reference)
- [Change capture at the connector](/patterns/change-capture-at-the-connector)
