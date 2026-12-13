---
title: Monthly Billing Close
sidebar_position: 2
description: "A monthly invoicing run against the ERP, with a business schedule, a command and event pair, a file by reference, idempotent invoices and partial failure."
keywords: ["integration case study", "ERP integration", "EDI integration", "integration architecture"]
image: /img/previews/case-studies.png
---

Every delivery of a month has to be invoiced on the first day of the next one. That means tens of thousands of lines created in the ERP without saturating it, then one invoice sent to each customer. Four mechanisms meet here (a time trigger, a command and event pair, a document carried by reference, a batch that tolerates partial failure), and the case is about how they fit together on one night.

:::note[Reference scenario]
The times, windows and thresholds of this reference scenario are examples to adapt to your systems and your calendar.
:::

## The situation

Finance closes the month on its first day, in an ERP that holds both the deliveries and the invoices, that the whole company uses by day, and whose owner accepts heavy work only at night. Customers receive their invoices through the messaging system.

| Element | Value in the scenario |
|---|---|
| Trigger | The first day of the month, 2 a.m., in the time zone of the head office |
| Volume | Tens of thousands of delivery lines, grouped into one invoice per customer |
| Window agreed with the ERP owner | 2 a.m. to 5 a.m., at a maximum rate the owner sets |
| Business owner | The finance department |
| Criticality | Class 1 at the end of the month, with an on-call team and an immediate alert |

![The close runs at night, inside the window the ERP owner grants](/img/diagrams/290-billing-situation.drawio.png)

## What makes it difficult

- **Nothing asks for the close.** No user, no partner and no event starts it. Only the calendar does. In many estates this kind of schedule ends up written in the code of a connector, where finance cannot see it and the ERP team cannot plan around it.
- **The extraction is long.** Extracting a month of deliveries takes minutes. A synchronous call of that length times out, is retried, and runs the extraction twice.
- **The result is large.** A month of lines does not fit in a message.
- **The ERP must not be flooded.** Creating tens of thousands of invoices as fast as possible would slow every other user of the ERP.
- **One bad customer must not stop the close.** A customer with an incomplete address or a blocked account is a normal occurrence, not a reason to leave every other customer uninvoiced.
- **A restart must not invoice twice.** If the close stops halfway, at 3:40 a.m., the on-call engineer must be able to restart it without creating a second invoice for the customers already done.

![A close written as one job in the connector breaks at four places](/img/diagrams/291-billing-naive-close.drawio.png)

## The chain, step by step

![The monthly billing close with a time trigger owned by billing-flow, a command and event pair with cnx-erp and a file carried by reference](/img/diagrams/20-monthly-billing-close.drawio.png)

| Step | Role | Trigger | Message |
|---|---|---|---|
| 1. Start the close on the first of the month at 2 a.m. | `billing-flow` | Time | — |
| 2. Ask for the extraction of the deliveries of the month | `billing-flow` → `cnx-erp` | — | Command `erp.extraction.requested` |
| 3. Extract, drop the file into object storage | `cnx-erp` | Event (the command) | Document: event `erp.extraction.ready`, with reference and fingerprint |
| 4. Read the file as a stream, group by customer, calculate | `billing-flow` | Event | — |
| 5. Create each invoice in the ERP, at a limited rate | `billing-flow` → `cnx-erp` | — | Synchronous call, idempotency key customer + period |
| 6. Publish the report (created, rejected, amount) | `billing-flow` | — | Event `billing.close.finished` |
| 7. Send each issued invoice to its customer | `cnx-messaging` | Event `billing.invoice.issued` | Delivery to the messaging system |

## Walking through the chain

![The close over the night, from the schedule to the report](/img/diagrams/292-billing-sequence.drawio.png)

**Starting.** Why does the schedule sit in `billing-flow` rather than in the ERP connector? Because finance is the one who may move the date of the close. The catalog declares it, expression and time zone included, along with its window and its volume. With three instances of the flow deployed, the platform still runs it on one only.

**Extracting.** No call to the ERP holds a connection open for minutes. Instead `billing-flow` sends `erp.extraction.requested` and waits for an event. On its side, `cnx-erp` runs the extraction, writes the result to object storage and publishes `erp.extraction.ready` with the location of the file and its fingerprint. A deadline guards the wait; at 3 a.m. without the event, the on-call engineer is alerted.

**Calculating.** Memory must not grow with the size of the month, so the file is read as a stream. Lines are grouped by customer before the billing rules apply. Those rules belong to finance and live in the flow; reading and writing the ERP is all the connector knows.

**Creating.** Invoices go through `cnx-erp` one call at a time, at the rate agreed with the ERP owner, each with an idempotency key built from the customer and the period. Asked twice for the same invoice, the connector recognizes the key and returns the one it already created. That is what makes a stop at 3:40 a.m. harmless. The on-call engineer restarts the close from the top of the file, the invoices already created come back unchanged, and creation resumes at the first customer that has none.

**Reporting and sending.** `billing.close.finished` ends the night with the amount invoiced and the customers rejected, while each invoice's own `billing.invoice.issued` event lets `cnx-messaging` send it at its own pace, so a slow messaging system never holds up the close.

## Design decisions

| Decision | Alternative set aside | Why |
|---|---|---|
| The schedule lives in the billing flow | A scheduled job inside the ERP connector | Changing the date of the close would mean changing the connector, whose owner is the ERP team ([D1](/principles/d-triggering)) |
| The extraction is a command and event pair | A synchronous call to an extraction service | A call of several minutes times out and is retried; the pair survives an interruption ([C1](/principles/c-circulation), [command and event pair](/patterns/command-event-pair)) |
| The file travels by reference | The lines published one by one, or the file in a message | The bus is no file system; the stored file can be replayed and audited ([C4](/principles/c-circulation)) |
| Each invoice has an idempotency key | A restart from the beginning after cleaning up by hand | A restart resumes where it stopped without duplicates ([E1](/principles/e-reliability)) |
| A customer in error is rejected with its reason | The close stops at the first error | One customer must not block thousands ([E2](/principles/e-reliability)) |
| Sending is driven by an event | The flow calls the messaging system itself | The close does not depend on the messaging system being available at 3 a.m. ([C2](/principles/c-circulation)) |

![The extraction is a command and an event, never a call of several minutes](/img/diagrams/293-billing-extraction-decision.drawio.png)

## When something goes wrong

| Failure | What happens | Who is told |
|---|---|---|
| The close has not started at 2:15 a.m. | The absence alert fires | On-call engineer of the billing team |
| The extraction event has not arrived by 3 a.m. | The wait expires; the action planned at expiry runs | On-call engineer |
| The ERP refuses one invoice | The customer is rejected with its reason; the close goes on | Finance, in the report |
| The ERP becomes slow | The connector retries within its limit, then reports the error; the flow pauses | On-call engineer and ERP owner |
| The flow stops at 3:40 a.m. | It is restarted; invoices already created are recognized by their key | On-call engineer |
| The close is not finished at 5 a.m. | The end-of-window alert fires before the ERP returns to daytime use | On-call engineer and ERP owner |
| The messaging system is down | Events wait on the bus; invoices are sent when it returns | Messaging team |

![A stop at 3:40 a.m. resumes without a second invoice](/img/diagrams/294-billing-restart.drawio.png)

## Governance applied

- The schedule (expression, time zone) is declared outside the code, and the 2 a.m. to 5 a.m. window is reserved with the owner of the ERP, who sets the maximum rate ([D1](/principles/d-triggering), [D2](/principles/d-triggering)).
- One execution whatever the number of instances ([D4](/principles/d-triggering)).
- An absence alert fires if the close has not started at 2:15 or is not finished at 5:00 ([D3](/principles/d-triggering)).
- Criticality class 1 at the end of the month, with an on-call billing team, finance as business owner and priority replay from the error queue of the domain.
- The flow, its command, its events and its access to the ERP connector are declared in the same change, and the catalog shows that the close depends on two operations of `cnx-erp` ([F1](/principles/f-governance)).

![Who decides what in the monthly close](/img/diagrams/295-billing-governance.drawio.png)

## Principles at work

| Principle | Where |
|---|---|
| [D1, D2, D3, D4](/principles/d-triggering) | The schedule, owned by the flow, declared, watched and run once |
| [C4](/principles/c-circulation) | The extraction travels by reference |
| [E1](/principles/e-reliability) | The idempotency key customer + period |
| [E2](/principles/e-reliability) | Rejected customers and the report of the close |
| [E5](/principles/e-reliability) | The wait for the extraction, with a deadline |
| [A1](/principles/a-separation-of-responsibilities) | Billing rules in the flow, ERP format in the connector |

## See also

- [Scheduled run with a single execution](/patterns/scheduled-run-with-single-execution)
- [Command and event pair for long operations](/patterns/command-event-pair)
- [File ingestion by reference](/patterns/file-ingestion-by-reference)
