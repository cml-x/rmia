---
title: Command and Event Pair for Long Operations
sidebar_position: 5
description: "Run long operations such as extractions with a command and a completion event, instead of a synchronous call that times out and is retried."
keywords: ["integration patterns", "enterprise integration patterns", "event-driven architecture", "Apache Camel"]
image: /img/previews/patterns.png
---

Some operations take minutes, like a month of deliveries to extract, a report the system builds, a large export or a price recalculation. Holding a synchronous call open that long invites a timeout and then a retry. Here the flow sends a command instead, and the connector answers later with an event that points to the result. On the flow's side sits a wait with a deadline, so a result that never comes does not go unnoticed.

![A command and an event, with no synchronous call that lasts minutes](/img/diagrams/13-command-event-pair.drawio.png)

## Context

![Without the pattern, a long synchronous call is retried, and the operation starts twice](/img/diagrams/241-command-event-context.drawio.png)

A flow needs a result that its system takes several minutes to produce. Called synchronously, that operation ties up the caller and exceeds every reasonable timeout, until someone retries. What does the retry do? It starts the operation a second time, on a system still busy with the first.

Month ends and day ends are where these operations cluster (closing, billing, statements, exports for partners), and they are precisely the ones that hurt most when they run twice.

## Forces

- A long synchronous call is fragile, because a network interruption loses the work and a retry starts it again.
- Timeouts long enough for the slowest run hide real failures of the fast runs.
- The result is often large and does not fit in a message.
- The flow must know when the result is ready, and notice when it never comes.
- The same command sent twice must not start two operations.
- The connector must not call the flow back synchronously, which would reverse the direction of calls ([C1](/principles/c-circulation)).

## Solution

1. The **business flow** sends a command to the connector, such as "extraction requested", with a correlation identifier and the parameters of the operation. The identifier is derived from the business (billing of March for company 01), so that the same request always carries the same identifier.
2. The flow records a **wait** that says what it expects, until when, and what happens at expiry.
3. The **connector** checks whether an operation with that identifier is already running or done. If not, it runs the operation against its system, stores the result apart, and publishes an event such as "extraction ready" with the reference and the fingerprint of the result.
4. The flow subscribes to that event, closes the wait, and resumes its processing from the reference.
5. If the event has not arrived by the deadline, an **alert** goes to the owner and the action planned at expiry runs: send the command again under the same identifier, postpone, or stop the process.
6. When the operation fails, the connector publishes a **failure event** with the reason, under the same identifier, so that the flow does not wait for the deadline to learn it.

## Walking through it

![The monthly extraction as a command, a wait, then an event with a reference](/img/diagrams/242-command-event-sequence.drawio.png)

1. On the first of the month at 02:00, `billing-flow` publishes `erp.extraction.requested` with the identifier `billing-2026-11-company01`, the period and the list of fields. It records a wait with a deadline at 06:00.
2. `cnx-erp` receives the command. No extraction with that identifier exists. It starts the extraction of the deliveries of November in the ERP, at the rate agreed with the owner of the ERP.
3. Eighteen minutes later (an illustrative duration), the extraction is done. The connector stores the file in file storage, computes its fingerprint and publishes `erp.extraction.ready` with the identifier, the reference, the fingerprint and the number of lines.
4. `billing-flow` receives the event, closes its wait, reads the file as a stream and groups the deliveries by customer to prepare the invoices.
5. Had the ERP been down, `cnx-erp` would have published `erp.extraction.failed` with the reason; the flow would have alerted the owner of billing and scheduled a new request at 03:00, under the same identifier.

## Variants

![Four variants of the pair](/img/diagrams/243-command-event-variants.drawio.png)

| Variant | When | What changes |
|---|---|---|
| Accepted, then ready | The command comes from an outside caller through an entry | The entry answers "accepted" with the identifier at once; the caller follows the status or receives a notification |
| Progress events | The operation is long and the owner wants to see it move | The connector publishes intermediate events (10 %, 50 %) under the same identifier; the deadline stays on completion |
| Result small enough | The result fits in a message, such as a total | The event carries the result itself; no storage is needed |
| Scheduled command | The operation is part of a business calendar | The command is sent by a [scheduled run](/patterns/scheduled-run-with-single-execution) of the flow |

## Failure modes

![When no event arrives, the deadline expires, the owner is alerted and the command is sent again](/img/diagrams/244-command-event-no-answer.drawio.png)

| What fails | What the pattern does | What a reviewer checks |
|---|---|---|
| The command is sent twice | The connector recognizes the identifier and does not start a second operation | The identifier is derived from the business, never generated at random for each send |
| The connector restarts during the operation | It resumes or restarts the operation under the same identifier | The state of running operations survives a restart |
| The operation fails | A failure event carries the reason | Failure events exist in the contract of the connector |
| No event arrives | The deadline expires; alert and planned action | Each wait has a deadline, an owner and an action |
| The result is read twice | The file is read again from storage; nothing changes | Processing of the result is idempotent |

## Principles applied

| Principle | How |
|---|---|
| [C1](/principles/c-circulation) | No long synchronous call; the connector never calls the flow back synchronously |
| [C4](/principles/c-circulation) | The result travels by reference |
| [E5](/principles/e-reliability) | The wait has an owner and a deadline |
| [E1](/principles/e-reliability) | A command sent twice produces one extraction, through its correlation identifier |
| [F3](/principles/f-governance) | The correlation identifier links the command, the event and the result |

## Consequences

The flow stays free during the operation, a retry under the same identifier starts nothing new, and an extraction that slows down as volumes grow changes no timeout.

There is a price. Where one call used to do, there is now a wait to persist and an event to subscribe to. Each connector contract gains a command and two events (`ready` and `failed`), and the connector has to keep the state of running operations across its own restarts. For something that takes a few seconds, a [synchronous request](/patterns/request-through-an-entry) remains the simpler choice.

## When not to use it

![Is a command and event pair the right exchange?](/img/diagrams/245-command-event-when-not.drawio.png)

- When the operation lasts a few seconds and the caller needs the answer to go on, a synchronous request is enough.
- If the caller does not need to know when the operation finishes, a single event, with no wait, is enough.
- Where the "operation" is the distribution of data that changes over time, [reference data distributed by events](/patterns/reference-data-by-events) fits better than repeated extractions.

## How to verify

- No synchronous call in the catalog has a timeout longer than a few seconds.
- Each command in a connector contract has its completion event and its failure event.
- A test sends the same command twice and checks that one operation runs.
- A test stops the connector during an operation and checks that the flow is alerted at the deadline.
- The identifier of a command can be found in the logs of the flow, of the connector and in the metadata of the result.

## Related patterns

![How this pattern connects to the others](/img/diagrams/246-command-event-related.drawio.png)

Readers of Hohpe and Woolf will recognize an asynchronous Request-Reply, with a Correlation Identifier and a Claim Check for the result (*Enterprise Integration Patterns*, 2003). Its other half, the wait kept by the flow, has its own page, [wait with an owner and a deadline](/patterns/wait-with-a-deadline).

## Example

On the first of the month, `billing-flow` asks for the previous month's deliveries. `cnx-erp` extracts them, drops the file into storage and publishes `erp.extraction.ready` with its reference; the flow then reads the file as a stream and groups the lines by customer. The full case is told in [monthly billing close](/case-studies/monthly-billing-close), and [system connectors with Apache Camel](/reference-implementation/camel-connectors) shows one implementation.

## See also

- [Wait with an owner and a deadline](/patterns/wait-with-a-deadline)
- [File ingestion by reference](/patterns/file-ingestion-by-reference)
- [E · Reliability](/principles/e-reliability)
