---
title: File Ingestion by Reference
sidebar_position: 4
description: "Ingest partner files safely by detecting complete files, rejecting duplicates by fingerprint, storing the file and publishing only its reference."
keywords: ["integration patterns", "enterprise integration patterns", "event-driven architecture", "Apache Camel"]
image: /img/previews/patterns.png
---

Orders, tracking updates, price lists and bank statements still arrive as files dropped by partners and internal systems. Here the entry waits until a file is complete, turns away duplicates, stores it, and publishes a message carrying nothing but its reference. Line-by-line processing and the batch report are the flow's job.

Files remain among the most common ways organizations exchange data. They are also among the least governed.

![A file ingested complete, once, by reference and line by line](/img/diagrams/12-file-ingestion-by-reference.drawio.png)

## Context

![Without the pattern, three ordinary accidents happen with no error for any of them](/img/diagrams/234-file-context.drawio.png)

One file may hold hundreds or thousands of records. It can show up half written, show up twice, or never show up, and a single bad line must not hold back the rest. Often the sender sits outside the organization, with its own calendar, its own format and its own idea of what "sent" means.

## Forces

- An event bus is not a file system, and a large file does not belong in a message.
- A file read before it is fully written produces a truncated batch, which often passes validation because each line is valid.
- The same file may be dropped twice, by mistake or by a retry of the sender, sometimes under another name.
- A batch rejected as a whole turns one wrong line into a general incident.
- A file that never arrives produces no error, and its absence is often noticed by a customer.
- Several instances of the entry may watch the same folder and read the same file at once.

## Solution

1. The **entry** detects a complete file, through a marker file or a read lock agreed with the sender. Without such an agreement, it waits until the size of the file has not changed for a declared time.
2. It computes the **fingerprint** of the file and ignores a file it has already received, whatever its name.
3. It **stores** the file apart, unchanged, and publishes a document message with its reference and its fingerprint.
4. The **business flow** reads the file as a stream, splits it into business records and processes each one with an idempotency key.
5. Each line in error is **rejected with its reason**; the others go through.
6. The flow publishes a **report** of the batch: received, processed, rejected.
7. The trigger is **declared** with its expected window, and an alert goes to the business owner when no file has arrived by the deadline.
8. One consumer reads the drop folder, whatever the number of instances of the entry.

![One wrong line is rejected with its reason; the batch goes on](/img/diagrams/238-file-partial-failure.drawio.png)

## Walking through it

![A file of 200 orders is stored once, published by reference and processed line by line](/img/diagrams/235-file-sequence.drawio.png)

1. A distributor drops `orders-0412.edi` into its folder, then `orders-0412.edi.done` once the transfer is finished.
2. `edi-gateway` sees the marker, reads the file once, computes its fingerprint and checks its registry of received files. The fingerprint is new.
3. The entry stores the file in file storage and publishes `edi.orders.received` with the reference, the fingerprint, the sender and the number of lines.
4. `sales-flow` receives the event, opens the file from storage as a stream and translates each order into the published language of sales.
5. For each order, it calls `cnx-erp` with the order number of the distributor as idempotency key. An order for an unknown item is rejected with its reason; the 199 others are created.
6. The flow publishes the report, with 200 received, 199 created and 1 rejected. The rejected line goes back to the distributor in its order response.
7. At 10:20 the distributor, after a network error on its side, drops the same file again under the name `orders-0412-retry.edi`. The fingerprint is known, so the entry logs the duplicate and publishes nothing.

## Detecting a complete file

![A marker file tells the entry that the transfer is finished](/img/diagrams/236-file-complete-marker.drawio.png)

| Method | How it works | Limit |
|---|---|---|
| Marker file | The sender writes a second, empty file when the first is complete | The sender must agree to write it |
| Rename on completion | The sender writes under a temporary name, then renames | Depends on the transfer protocol and the sender's tool |
| Read lock | The entry takes a lock the sender also respects | Works only on shared file systems that support it |
| Stable size | The entry waits until the size has not changed for a declared time | A slow transfer can still be read too early; the delay adds latency |
| Checksum in a trailer | The last line carries a count or a total of the file | Requires a format that has one, such as many EDI standards |

Each sender agrees on a method, recorded in the declaration of the trigger. Stable size is a fallback. Never the default.

## Failure modes

![The same file under another name is recognized by its fingerprint](/img/diagrams/237-file-duplicate.drawio.png)

| What fails | What the pattern does | What a reviewer checks |
|---|---|---|
| A file is read while still being written | The marker or the lock prevents it | The completion method is declared per sender |
| The same file is dropped twice | The fingerprint is known; the second is ignored and logged | The registry of fingerprints is shared by all instances and kept long enough |
| One line is wrong | That line is rejected with its reason; the batch goes on | The report counts rejected lines; rejections reach someone who can act |
| The flow stops in the middle of a file | It restarts from the stored file; idempotency keys prevent duplicates | Each record carries a business idempotency key |
| No file arrives | The absence alert fires at the end of the window | The window and the owner of the alert are declared |
| Two instances read the same file | One consumer only reads the folder | The single consumer is enforced by the platform |

## Principles applied

| Principle | How |
|---|---|
| [C4](/principles/c-circulation) | The file travels by reference, with its fingerprint |
| [A2](/principles/a-separation-of-responsibilities) | The format of the file is translated by one entry |
| [E1](/principles/e-reliability) | Each record carries an idempotency key; a replay creates no duplicate |
| [E2](/principles/e-reliability) | One wrong line does not block the batch; each batch has its report |
| [D2, D3](/principles/d-triggering) | The window is declared, and an absence raises an alert |
| [D4](/principles/d-triggering) | One consumer reads the drop folder, whatever the number of instances |

## Consequences

Because the file is stored, it can be replayed and audited, with its fingerprint (a hash of its content) as proof that nothing changed. When a partner argues weeks later that "we sent you that order", the stored file and its report close the discussion.

Onboarding gets cheaper too. A new partner on a standard format is just another profile of an existing entry; no new code.

There is a bill. Someone has to operate the file store, secure it and purge it after the retention period. Fingerprints add a registry, one more piece of state shared between instances. And line-by-line processing runs slower than a bulk load; is the robustness worth it? As soon as lines are independent of each other, yes.

## When not to use it

- The records are not independent, such as an accounting journal that must balance. The batch is then accepted or rejected as a whole, and the report says why.
- The sender can send events or calls one record at a time, in which case a file adds a delay and a format for nothing.
- The file is small and internal, and both sides are under the same owner. The pattern still applies, but stable size and a short window may be enough.

## How to verify

- Each drop folder appears in the catalog with its sender, its format, its completion method, its window and its owner.
- No message on the bus exceeds the maximum size set by the platform; documents carry a reference and a fingerprint.
- A test drops the same file twice under two names and checks that it is processed once.
- A test drops a file with one wrong line and checks the report and the rejection.
- A test drops no file and checks that the alert reaches the owner at the end of the window.

## Related patterns

![How this pattern connects to the others](/img/diagrams/239-file-related.drawio.png)

Hohpe and Woolf call the storage of a large payload apart, with only a key in the message, a Claim Check, and the duplicate check an Idempotent Receiver; splitting a batch into records is their Splitter (*Enterprise Integration Patterns*, 2003). The exchange in the other direction, files sent to a partner, is described in [a partner that sends and receives](/patterns/partner-in-and-out).

## Example

Several times a day, the last time before 10 a.m., a distributor drops EDI order files. `edi-gateway` spots each complete file, ignores one dropped twice, and publishes `edi.orders.received` with the reference. Lines naming an unknown item come back refused in the response to the distributor; every other line becomes an order.

The full walkthrough is in [EDI orders from a distributor](/case-studies/edi-orders-from-a-distributor), and one implementation in [entries with Apache Camel](/reference-implementation/camel-entries).

## See also

- [A partner that sends and receives](/patterns/partner-in-and-out)
- [Onboarding a new carrier](/case-studies/onboarding-a-carrier)
- [D · Triggering](/principles/d-triggering)
