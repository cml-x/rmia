---
title: Compensation Across the Steps of a Process
sidebar_position: 9
description: "Undo the completed steps of a multi-system process when a later step fails, with compensating actions owned by the business flow (saga)."
keywords: ["integration patterns", "enterprise integration patterns", "event-driven architecture", "Apache Camel"]
image: /img/previews/patterns.png
---

Reserving the stock in the WMS, creating the order in the ERP and taking the payment with the provider involve three systems and three commits, with no shared transaction. If the payment fails, the reservation and the order are already real and have to be undone. Who undoes them? The business flow, because it alone knows the sequence. Connectors retry what is technically transient and then report; they never decide.

![In a compensation, the flow undoes the steps already done in reverse order](/img/diagrams/17-compensation.drawio.png)

## Context

![Without the pattern, a process that fails halfway leaves effects behind](/img/diagrams/269-compensation-context.drawio.png)

Stop a multi-system sequence halfway and it leaves debris. Stock stays reserved for an order that never came to exist; an order waits for an invoice nobody will issue; a customer is charged for an order that was refused. Distributed transactions would prevent this in theory. In practice an ERP, a WMS and a payment provider rarely agree on one (and where they do, every system holds its locks for as long as the slowest participant takes). So the model lets each system commit its own step. What it then requires is one component that remembers which steps went through and knows the inverse of each. Since that is knowledge about the business sequence, not about any system's format, it sits in the business flow ([A1](/principles/a-separation-of-responsibilities)).

## Forces

- Only the flow knows that a stock reservation must be released when billing fails.
- Only the connector knows whether an error of its system is transient.
- Retries at several levels multiply each other and overload the system ([E4](/principles/e-reliability)).
- Some effects cannot be undone, such as a parcel shipped, an e-mail sent, or a payment captured and settled. They need a business answer (a return, a credit note, an apology), never a technical rollback.
- A compensation can itself fail, and must not be lost.
- Between a step and its compensation, other components may see a state that will be undone.

## Solution

1. For each step, the **business flow** defines an inverse action: release the reservation, cancel the order, refund the payment. A step without a possible inverse is placed as late as possible in the process.
2. The flow records each step as it completes, with what is needed to undo it (the reservation number, the order number).
3. The **connector** retries a technical failure a bounded number of times, then reports the error to the flow. It never decides the fate of the process.
4. When a step fails for good, the flow runs the inverse actions of the steps already done, in reverse order.
5. Each inverse action is idempotent, so that it can be run again after a crash.
6. A compensation that fails ends in the error queue of the flow, with an alert to its owner. The process is marked as needing attention, never as completed.

| Role | What it does when a step fails |
|---|---|
| Entry | Rejects invalid input to the emitter, before any step runs |
| Business flow | Decides the fate of the process and runs the inverse actions |
| Connector | Retries technical failures, then reports the error |

## Walking through it

![When the payment of a web order fails, the steps done are undone in reverse order](/img/diagrams/270-compensation-sequence.drawio.png)

Take a web order for three items, arriving at `sales-flow`.

1. The flow asks `cnx-wms` to reserve the three items. The WMS returns reservation R-881. The flow records the step as reserved, R-881.
2. The flow asks `cnx-erp` to create the order. The ERP returns order 4711. The flow records the step as created, 4711.
3. The flow asks `cnx-payment` to take the payment. The provider answers with a timeout. The connector retries once, gets a second timeout, and reports a technical failure to the flow.
4. The flow decides that the process has failed. It reads its recorded steps in reverse order.
5. It asks `cnx-erp` to cancel order 4711. Cancelling an order already cancelled returns success, so the request can be repeated safely.
6. It asks `cnx-wms` to release R-881, with the same guarantee.
7. The flow marks the order as refused and publishes the fact, so that the web shop can tell the customer.

Should step 6 fail, the release lands in the error queue of `sales-flow` carrying R-881, and the owner of the flow gets an alert. Until someone replays it, those three items stay reserved.

Blocked stock is a nuisance a person can see in `sales-flow`'s error queue; forgotten stock is a silent inventory error.

Step 3 hides the hard case. A timeout says nothing about what the provider did, since the money may have moved and only the answer got lost. Two designs hold up. Either the flow sends a refund request that the provider accepts even when no payment exists, or it asks for the payment status before deciding anything. Which one applies depends on the provider's API, and the flow's design has to say it.

![After a timeout on a payment, the step may have happened](/img/diagrams/273-compensation-lost-answer.drawio.png)

## Variants

![Orchestrated inside a domain, choreographed between domains](/img/diagrams/271-compensation-variants.drawio.png)

| Variant | How the steps are coordinated | Where compensation lives |
|---|---|---|
| Orchestrated | One business flow calls each step and keeps the list of steps done | In that flow, in one place |
| Choreographed | Each domain reacts to the events of the others | In each domain, triggered by a "failed" event |

Inside a domain the model prefers orchestration; between domains, choreography. Once a sequence crosses a domain boundary, each domain undoes its own steps on receiving another domain's failure event. Following such a compensation end to end then rests on the chain identifier alone ([F3](/principles/f-governance)). How readable that stays at scale is an open point, discussed as Q5 in [Limits, trade-offs and open questions](/model/limits-and-open-questions).

## Failure modes

![A compensation that fails is kept, with an alert, until someone replays it](/img/diagrams/272-compensation-fails.drawio.png)

| What fails | What the pattern does | What a reviewer checks |
|---|---|---|
| A step fails after earlier steps succeeded | The flow runs the inverse actions in reverse order | Each step has a documented inverse action |
| The flow crashes during compensation | It resumes from its recorded steps; inverse actions are idempotent | Steps are persisted; inverse actions tested twice in a row |
| A compensation fails | It goes to the error queue with an alert | No compensation error is only logged ([E3](/principles/e-reliability)) |
| A connector retries, and so does the flow | Not allowed, because retries live in the connector only | Retry settings exist in connectors only ([E4](/principles/e-reliability)) |
| The answer of a step is lost (timeout) | The flow treats the step as possibly done | The inverse action tolerates a step that did not happen |
| A step cannot be undone | The flow runs a business action instead | The design states what the process becomes in that case |

## Principles applied

| Principle | How |
|---|---|
| [E4](/principles/e-reliability) | Each error is handled by the role that understands it; retries at one level |
| [E1](/principles/e-reliability) | Steps and inverse actions are idempotent |
| [E3](/principles/e-reliability) | A failed compensation is observable and can be replayed |
| [E2](/principles/e-reliability) | A failure leaves the process in a known state, visible to its owner |
| [A1](/principles/a-separation-of-responsibilities) | The decision to compensate stays in the flow |
| [F3](/principles/f-governance) | Steps and compensations carry the chain identifier |

## Consequences

Every run ends in a known state, completed or compensated, with the intermediate steps on record. Each error is handled once, by the component that understands it, which keeps retry storms away from the systems.

None of this is free. An inverse action has to be designed with the business and tested as seriously as the step it reverses, for every step. The systems must also expose the undo operations (cancel, release, refund). Some packaged systems simply don't, and then the pattern needs a workaround before it needs code.

And there is a window. Between a step and its compensation, other components can observe a state that is about to disappear, such as an order visible for a few seconds or a stock level briefly too low. Where even that window is unacceptable, Q2 of [Limits, trade-offs and open questions](/model/limits-and-open-questions) takes over.

## When not to use it

- When the process touches a single system that offers a transaction. The system's own transaction is simpler and stronger.
- When no step can be undone at all. The process then needs a validation before any step, and a business procedure for failures after the point of no return.
- When the steps are independent and can each fail without affecting the others. Each one is retried or reported on its own.

## How to verify

- The design of each multi-step process lists its steps, their inverse actions, and the steps that cannot be undone with what replaces them.
- Tests make each step fail in turn and check the final state of every system.
- Tests run each inverse action twice and on a step that did not happen.
- Retry settings exist in connectors only.
- The error queue of each flow is monitored, with an owner named in the catalog ([A4](/principles/a-separation-of-responsibilities)).

## Related patterns

![How this pattern connects to the others](/img/diagrams/274-compensation-related.drawio.png)

Readers will recognise the Saga, described by Garcia-Molina and Salem in 1987 for long transactions split into steps, each paired with a compensating action run in reverse order. Its orchestrated variant is what Hohpe and Woolf call a Process Manager in Enterprise Integration Patterns. What RMIA adds is the split of work between roles. Connectors retry and report. Flows decide and compensate. Entries reject bad input before any step has run.

## Example

Billing fails after the stock was reserved. `cnx-erp` retried twice, then reported the error to `sales-flow`, which released the reservation and marked the order as refused. At no point did the connector cancel the order on its own initiative.

For the same split applied to a synchronous order, see the [web order capture](/case-studies/web-order-capture) case study.

## See also

- [E · Reliability](/principles/e-reliability)
- [Synchronous request through an entry](/patterns/request-through-an-entry)
- [Business flows with Apache Camel](/reference-implementation/camel-business-flows)
