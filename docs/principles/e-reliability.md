---
title: "Reliability of Integration Chains (Principles E1 to E6)"
sidebar_label: "E · Reliability"
sidebar_position: 5
description: "Principles E1 to E6 make processing replayable, tolerate partial failure, lose nothing silently, place error handling and waits, and check consistency."
keywords: ["integration principles", "integration architecture", "integration governance", "event-driven architecture"]
image: /img/previews/principles.png
---

Messages arrive twice. Part of a batch is wrong, a system fails, an expected answer never comes. Six principles keep a distributed chain correct through all of that, and none of them prevents failure; they keep a failure contained and get it to the right person, who can recover without making things worse.

![The path of a message that fails, through retry at one level, error queue, alert and safe replay](/img/diagrams/129-e-family-overview.drawio.png)

| Id | Principle | Level |
|---|---|---|
| E1 | Every processing can be replayed | must |
| E2 | Partial failure is tolerated and visible | must |
| E3 | No silent loss | must |
| E4 | An error is handled by the role that understands it | must |
| E5 | A wait has an owner and a deadline | must |
| E6 | Consistency is checked, never assumed | should |

At any given moment, some part of an integration estate is failing. A partner sends a bad line (line 14, unknown item code), the ERP is in maintenance, a network path drops, an instance restarts halfway through a batch. Chains built for the happy path pass their tests and then fail in production in ways nobody predicted. This family starts from the unhappy path and asks what happens on it.

## E1 · Every processing can be replayed

**Level: must.** Any processing can be run again without producing a duplicate effect. Each message carries a business idempotency key, such as an order number, or a customer and a period.

![Yam walks a route it has already walked, over its own footprints, and the system holds one delivered load only](/img/illustrations/replay-the-journey.svg)

![Two requests with the same business key give one invoice](/img/diagrams/130-e1-replay-without-duplicate.drawio.png)

### Why

Can a message arrive twice? Always. A consumer crashes after processing but before acknowledging; a producer retries after a timeout although the request had in fact succeeded. Recovering from any incident also replays part of the work. Should a replay create a second order or a second invoice, each incident becomes two.

Replay is safe only with a business key. A technical message identifier changes when a partner resends the message or a restart regenerates it, whereas an order number (or a customer and a period, for an invoice) stays the same.

### What it looks like

| Conforms | Does not conform |
|---|---|
| Invoice creation keyed by customer and period; a second request returns the existing invoice | An invoice created twice after a closing was restarted |
| Order creation keyed by the distributor's order number | Order creation keyed by a generated message identifier |
| A file recognized by its fingerprint and ignored the second time | The same file processed twice after the partner resent it |

### What goes wrong without it

At 3:40 a.m. a node restarts and the monthly closing stops. The on-call engineer starts it again from the beginning. Some 6,000 customers get two invoices, and finance spends a week on credit notes.

### Hard cases

- Some systems offer no idempotent operation. The connector then checks before writing (does an order with this external number exist?) and accepts the small window in which two checks can pass together, or uses a lock on the key.
- An effect outside the organization (an e-mail, a payment) cannot be taken back. It is the last step of a chain, keyed like the others, and its connector refuses a second execution with the same key.
- Idempotency keys have a lifetime. A key kept forever grows without limit; a key kept too short lets an old replay through. The lifetime covers the longest replay the organization would do.

### How to verify

- A full replay test of each flow before it goes to production, which runs the same input twice and compares the effects.
- Each contract names its idempotency key.

## E2 · Partial failure is tolerated and visible

**Level: must.** A batch does not fail as a whole because of one item. Each rejection has a reason and a recipient, and each batch produces a report of the items received, processed and rejected.

![A file of 200 lines gives 199 orders, one refusal with its reason, and a report](/img/diagrams/131-e2-partial-failure.drawio.png)

### Why

One wrong line out of ten thousand is a local anomaly, until the whole batch is blocked for it. Then the partner waits for all of its orders, and the customers behind the other 9,999 lines go unserved.

Tolerating the failure covers half the rule. Unseen, a rejected item is just a silent loss ([E3](#e3--no-silent-loss)), so the report states what came in, what was processed and what was rejected, and every rejection reaches someone able to act on it.

### What it looks like

| Conforms | Does not conform |
|---|---|
| A line with an unknown item is refused in the order response; the other lines become orders | A partner file rejected entirely, with no sign of the faulty line |
| A customer with an incomplete address is rejected from the closing; the closing goes on | The closing stops at the first customer in error |
| The batch report lists received, processed, rejected, with reasons | A log line "batch finished with errors" |

### What goes wrong without it

Among the 400 orders of a distributor's file, one is for a discontinued item, and the entry rejects the whole file. All the distributor's system knows is that the file was refused, so it sends it again every 15 minutes. By evening, sales administration has a queue of identical rejections and not a single order.

### Hard cases

- Some batches must be all or nothing, such as a payment file whose total must match a bank statement. They are declared as such, and the reason is written in the contract.
- An item can depend on another one in the same batch (an order and its lines). The unit of rejection is the smallest unit that makes sense on its own.
- A batch where most items are rejected is itself an anomaly. Above a threshold, the report raises an alert even if each rejection has a reason.

### How to verify

- Every batch processing publishes its report.
- Each rejection reason is in a list known to the business owner.

## E3 · No silent loss

**Level: must.** Every message that fails ends up in a state that can be observed and replayed, and raises an alert to the owner of the component.

![A failed message goes to the error queue, raises an alert to the owner and can be replayed](/img/diagrams/132-e3-no-silent-loss.drawio.png)

### Why

Logging an error amounts to losing the data quietly. People read logs once they already know something is wrong (and a lost order raises no complaint until the customer calls), so finding the message takes hours, if the log still has it.

Moved to an error queue (`sales.dlq`, say), a failed message keeps its content and context, chain identifier included. Alerted, the owner sees what failed and why; the replay comes once the cause is fixed.

### What it looks like

| Conforms | Does not conform |
|---|---|
| A message that fails after retries goes to the error queue of the domain, with its reason | An exception caught, written to a log, then ignored |
| The owner of the component receives an alert with a link to the message | The alert goes to a shared mailbox no one reads |
| Replay from the error queue is a standard operation | Replay means rebuilding the message by hand from logs |

### What goes wrong without it

A malformed address makes an event of `sales.order.created` fail in the warehouse connector, which logs the error and acknowledges the event so as not to block the queue. Nobody prepares the order. 9 days later, the customer calls.

### Hard cases

- An error queue that grows without anyone emptying it is a silent loss with extra steps. Each error queue has an owner and an alert on its size and age.
- Some messages can never succeed (an order for a customer that was deleted). They are closed with a reason, and the closing is visible, never a deletion.
- Personal data in error queues follows the same retention rules as everywhere else.

### How to verify

- Each component has its own monitored error queue.
- A failure test checks that a failing message reaches it and raises the alert.

## E4 · An error is handled by the role that understands it

**Level: must.** The entry returns what is invalid to the emitter. The business flow compensates the steps already done when a process fails. The connector retries technical failures, then reports the error. Technical retries happen at one level only.

![The entry returns invalid input, the flow compensates, the connector retries technical failures](/img/diagrams/133-e4-error-handled-by-the-right-role.drawio.png)

| Role | What it does with an error |
|---|---|
| Entry | Rejects invalid input to the emitter, with the reason |
| Business flow | Compensates the steps already done, decides what the process becomes |
| Connector | Retries technical failures, then reports the error to the flow |

### Why

Each role knows something the others do not. Cancelling a stock reservation is the flow's knowledge, recognizing a transient ERP error the connector's, and telling the emitter what was wrong the entry's. Handled by the wrong role, an error is handled badly or not at all.

Retries show it best. With the entry, the flow and the connector each retrying three times, one failed call to the ERP becomes 27 (3 × 3 × 3), just when the ERP is struggling. Only the connector knows the system, so only the connector retries.

### What it looks like

| Conforms | Does not conform |
|---|---|
| The connector retries a timeout once, then reports it | The entry, the flow and the connector each retry |
| The flow releases the reservation when the order creation fails | A connector that cancels an order on its own because billing failed |
| The entry returns "missing delivery address" to the web shop | The flow discovers the missing address three steps later and has no way to tell the emitter |

### What goes wrong without it

![Three attempts at three levels make twenty-seven calls; one retry at the connector makes two](/img/diagrams/136-e4-retries-multiply.drawio.png)

Here retries are configured at three levels. When the ERP slows down, each web shop request generates up to 27 calls, and the slow ERP collapses.

An outage of five minutes lasts an hour.

### Hard cases

- A business error and a technical error can look alike. "Customer blocked" returned by the ERP is a business answer, reported to the flow without retry; "connection reset" is technical, retried by the connector.
- Compensation is not always possible, since a parcel already shipped cannot be unshipped. The flow then decides what the process becomes (a return, a credit note), and that decision is part of its design ([compensation across the steps of a process](/patterns/compensation-across-steps)).

### How to verify

- The contract of each component describes its error policy, meaning what it rejects, what it retries and what it reports.
- Retry settings exist in connectors only.

## E5 · A wait has an owner and a deadline

**Level: must.** Every wait is persisted by the business flow that carries it, with a maximum delay and an action planned for when that delay is exceeded.

![Yam rests at an oasis beside a clock that marks the deadline and the post of the owner of the wait](/img/illustrations/waiting-at-the-oasis.svg)

![A wait recorded with its deadline ends with the acknowledgment or with an alert and a resend](/img/diagrams/134-e5-wait-with-owner-and-deadline.drawio.png)

### Why

Chains spend much of their time waiting for a partner's acknowledgment, a date of effect, the result of a long extraction (`erp.extraction.ready`) or an answer from another domain. Kept in memory, a wait vanishes at the next restart. Without a deadline it turns into a ghost process, never ending, unknown to anyone.

Persisted with a deadline, a wait can be listed with its age and acted on, and when the deadline passes the planned action (alert, new attempt or cancellation) runs by itself. Nobody has to remember.

### What it looks like

| Conforms | Does not conform |
|---|---|
| The flow records "acknowledgment of response 4711, deadline 2 hours, then alert and resend" | A partner answer awaited forever, without anyone knowing |
| A future price is recorded as a wait until its effective date | A future price held in memory until midnight |
| The inventory of waits shows each wait with its age | Waits are discovered when someone asks why an order is stuck |

### What goes wrong without it

After sending an order response to a distributor, the flow waits for the acknowledgment in memory. That afternoon it is redeployed. When the acknowledgment arrives it matches nothing, so the flow never learns the response was received, nor the distributor that it was expected.

### Hard cases

- Very long waits (weeks for an effective date) must survive many deployments and schema changes of the flow.
- The planned action at expiry is a business decision. Resending is right for an acknowledgment; cancelling is right for a reservation; alerting is the minimum.

### How to verify

- An inventory of the waits in progress, with their age.
- No wait without a deadline and an action.

## E6 · Consistency is checked, never assumed

**Level: should.** Wherever asynchronous exchanges make systems consistent only over time, a periodic reconciliation measures the gaps between the master system and its copies.

![A nightly reconciliation compares the prices of the ERP with the published prices and the till prices](/img/diagrams/135-e6-reconciliation.drawio.png)

### Why

Lose one event during an upgrade, or apply it out of order, and a gap opens that no error reports. As far as each component knows, it did its part correctly. The copies drift anyway, and only a comparison with the master shows it.

[C2](/principles/c-circulation) depends on reconciliation too. Asynchronous exchanges give up immediate consistency to gain availability, and reconciling is how the organization checks that this trade still holds.

### What it looks like

| Conforms | Does not conform |
|---|---|
| Every night, ERP prices, published prices and till prices are compared | A price gap between the web shop and the tills, discovered by a customer |
| Gaps above a threshold raise an alert to the owner of the copy | Gaps are found by chance during an audit |
| The reconciliation is cheap enough to run every night | A full comparison so heavy it runs once a quarter |

### What goes wrong without it

During a broker upgrade, one price event in 50,000 is lost. One store charges an old price for one item for three months. An inventory audit finds the gap, and with it a harder question: how many other items?

### Hard cases

- Not every copy needs a reconciliation. Critical ones do, which covers prices, stock and anything with a customer or legal impact. The level is should for that reason.
- A reconciliation that finds gaps must say what to do with them, whether to replay from the master, correct by hand, or investigate first.
- Copies are behind by design. The reconciliation allows for the normal delay and reports only gaps older than it.

### How to verify

- Each critical local copy has its reconciliation and an alert threshold.
- Reconciliation reports are kept and trended.

## How the six principles work together

| Pair | Relation |
|---|---|
| E1 and E3 | E3 keeps failed messages for replay; E1 makes the replay safe |
| E2 and E3 | E2 lets a batch go on past a bad item; E3 makes sure the bad item is not forgotten |
| E4 and [C1](/principles/c-circulation) | One direction of calls gives one place for retries |
| E5 and [D3](/principles/d-triggering) | D3 alerts on a trigger that did not come; E5 alerts on an answer that did not come |
| E6 and [B4](/principles/b-contracts-and-data) | B4 says copies derive from one master; E6 checks that they still do |
| E1 and [D4](/principles/d-triggering) | D4 prevents most double executions; E1 makes the rest harmless |

Nothing of this family shows in a demonstration. Idempotency keys, error queues, reports, persisted waits and reconciliations stay invisible while everything works, and they decide how bad a bad day gets.

## See also

- [Compensation across the steps of a process](/patterns/compensation-across-steps)
- [Wait with an owner and a deadline](/patterns/wait-with-a-deadline)
- [EDI orders from a distributor](/case-studies/edi-orders-from-a-distributor)
- [Monthly billing close](/case-studies/monthly-billing-close)
- [B · Contracts and data](/principles/b-contracts-and-data), B4 on local copies
