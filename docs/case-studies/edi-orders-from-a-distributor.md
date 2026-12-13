---
title: EDI Orders From a Distributor
sidebar_position: 3
description: "EDI order files from a distributor read once, orders created in the ERP, an order response returned and its acknowledgment awaited with a deadline."
keywords: ["integration case study", "ERP integration", "EDI integration", "integration architecture"]
image: /img/previews/case-studies.png
---

Several times a day, a large distributor drops EDI order files. Each file must be read once. Every order in it must be created in the ERP, an order response must go back to the distributor, and its acknowledgment must be awaited. Four mechanisms meet here: a file trigger, a document carried by reference, partial acceptance of a batch, and a wait with a deadline.

:::note[Reference scenario]
This case is one of the reference scenarios of the model. Times, windows and thresholds are examples, to adapt to the agreement with the partner.
:::

## The situation

Order files (EDI ORDERS messages) land on a file server several times a day, the last one before 10 a.m. on working days. In return the distributor expects an order response (ORDRSP) stating, line by line, what is accepted. It then acknowledges that response.

| Element | Value in the scenario |
|---|---|
| Incoming trigger | A file dropped on the server of the organization, before 10 a.m. on working days |
| Outgoing exchange | An order response dropped on the server of the distributor |
| Acknowledgment | Expected within 2 hours of the response |
| Business owner | Sales administration |

![Three exchanges with one distributor, each with its deadline](/img/diagrams/296-edi-situation.drawio.png)

## What makes it difficult

- **A file can be read before it is complete.** The distributor writes large files; reading one halfway produces a truncated batch that looks valid.
- **A file can arrive twice.** After a network incident, the distributor sends the same file again. Orders created twice are shipped twice.
- **A file can contain bad lines.** An item code unknown in the catalog, a discontinued product. Rejecting the whole file for one line holds up every other order of the distributor.
- **The distributor is on both sides.** It sends orders and receives responses. A single component for "the distributor" would mix two triggers, two directions and two sets of credentials.
- **A missing file raises no error.** If the distributor stops sending, nothing fails, and sales administration finds out when a buyer calls.
- **The acknowledgment can be lost.** Without a deadline, no one knows that the distributor never received the response.

![Four ways a partner file goes wrong without raising an error](/img/diagrams/297-edi-file-risks.drawio.png)

## The chain, step by step

![EDI orders read once by edi-gateway, created in the ERP by edi-sales-flow, answered through cnx-distributor, with a persisted wait for the acknowledgment](/img/diagrams/21-edi-orders.drawio.png)

| Step | Role | Trigger | Message |
|---|---|---|---|
| 1. Detect a complete file (marker file or read lock) | `edi-gateway` | File | — |
| 2. Compute the fingerprint, reject a duplicate, store the file | `edi-gateway` | — | Document: event `edi.orders.received` with reference |
| 3. Split into orders, check the items against the local copy of the item master | `edi-sales-flow` | Event | — |
| 4. Create each order in the ERP | `edi-sales-flow` → `cnx-erp` | — | Synchronous call, idempotency on the order number of the distributor |
| 5. Aggregate the results and ask for the response | `edi-sales-flow` → `cnx-distributor` | — | Command `distributor.response.to-send` |
| 6. Build the ORDRSP and drop it at the distributor | `cnx-distributor` | Event (the command) | Delivery to the partner |
| 7. Wait for the acknowledgment, 2 hours at most | `edi-sales-flow` | File (the acknowledgment), or time (deadline passed) | Persisted wait |

## Walking through the chain

![From the file to the acknowledgment, message by message](/img/diagrams/298-edi-sequence.drawio.png)

**Receiving.** Only `edi-gateway` reads the drop folder. Before reading, it waits for the marker file agreed with the distributor; it then computes the fingerprint of the file and compares it with those already received, so a second copy of the same file is ignored and logged. Once the file is stored, the entry publishes `edi.orders.received` with its reference. Translation from EDI into the published language of the sales domain happens in this component and nowhere else. Downstream, nobody knows what an EDI segment looks like.

**Checking.** `edi-sales-flow` reads the orders and checks each item against its local copy of the item master, fed by the events of the ERP connector (`erp.item.changed`). A call to the ERP per line would be the naive design. Reference data circulates as events instead ([reference data distributed by events](/patterns/reference-data-by-events)).

**Creating.** Each valid order goes to the ERP through `cnx-erp`. Its idempotency key is the distributor's order number, which the distributor never reuses, so an order that turns up in two different files is still created once.

**Responding.** Accepted and refused lines are gathered by the flow into one command for `cnx-distributor`. That connector builds the ORDRSP in the distributor's format and drops it on the distributor's server. Credentials are split the same way (the connector writes to the distributor, the entry reads from it).

**Waiting.** Then comes a wait of two hours, recorded by the flow, for the acknowledgment of this response, with an action planned at expiry. When the acknowledgment file arrives, the entry translates it and the flow closes the wait.

## Design decisions

| Decision | Alternative set aside | Why |
|---|---|---|
| The distributor has an entry and a connector | One "distributor" component that reads and writes | Two directions, two triggers, two sets of credentials, two contracts ([A2](/principles/a-separation-of-responsibilities), [partner in and out](/patterns/partner-in-and-out)) |
| A file is read only once complete | Reading on arrival | A truncated file produces a valid-looking partial batch |
| Duplicates are detected by fingerprint | Trusting the distributor not to resend | Resending is the normal reaction of a partner after an incident ([E1](/principles/e-reliability)) |
| An unknown line is refused in the response | Rejecting the whole file | One line must not hold up the other orders ([E2](/principles/e-reliability)) |
| Items are checked on a local copy | One ERP read per line | The item master circulates as events ([C2](/principles/c-circulation)) |
| The acknowledgment is a wait of the flow | No follow-up once the response is sent | A lost response must be noticed ([E5](/principles/e-reliability)) |

![The distributor gets an entry for what it sends and a connector for what it receives](/img/diagrams/299-edi-two-components.drawio.png)

## When something goes wrong

| Failure | What happens | Who is told |
|---|---|---|
| No file has arrived at 10 a.m. on a working day | The absence alert fires | Sales administration |
| The same file is dropped twice | The second copy is recognized by its fingerprint and ignored | Logged, no alert |
| A line names an unknown item | The line is refused in the ORDRSP; the other lines become orders | Sales administration, in the batch report |
| The ERP refuses an order | The order is refused in the response with its reason | Sales administration |
| The file server of the distributor is unreachable | The connector retries, then reports the error; the response waits in the error queue | Owner of the distributor connector |
| No acknowledgment within 2 hours | The wait expires, which raises an alert and plans a new sending | Sales administration |

![A response that is never acknowledged is noticed after two hours](/img/diagrams/300-edi-lost-acknowledgment.drawio.png)

## Governance applied

- The monitored folder, its window (before 10 a.m., working days) and the acknowledgment deadline are declared in the catalog ([D2](/principles/d-triggering)).
- An absence alert goes to the business owner, sales administration, if no file has arrived at 10 a.m. ([D3](/principles/d-triggering)).
- The incoming credentials are readable by `edi-gateway` only, the outgoing ones by `cnx-distributor` only.
- Opening the network path toward the server of the distributor is decided by the design authority and carried out by the platform team.
- An acknowledgment not received within 2 hours raises an alert and plans a new sending, because the wait has an owner and a deadline ([E5](/principles/e-reliability)).

![Who holds what in the exchange with the distributor](/img/diagrams/301-edi-governance.drawio.png)

## Principles at work

| Principle | Where |
|---|---|
| [A2](/principles/a-separation-of-responsibilities) | The EDI format is translated by the entry on the way in, by the connector on the way out |
| [C4](/principles/c-circulation) | The file travels by reference |
| [D3, D4](/principles/d-triggering) | Absence alert at 10 a.m.; one reader of the folder |
| [E1, E2](/principles/e-reliability) | Fingerprint and order number against duplicates; partial acceptance and report |
| [E5](/principles/e-reliability) | The wait for the acknowledgment |

## See also

- [File ingestion by reference](/patterns/file-ingestion-by-reference)
- [A partner that sends and receives](/patterns/partner-in-and-out)
- [Wait with an owner and a deadline](/patterns/wait-with-a-deadline)
