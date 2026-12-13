---
title: Wait With an Owner and a Deadline
sidebar_position: 8
description: "Persist every wait of a business process with an owner, a deadline and a planned action, so acknowledgments and dates are never forgotten."
keywords: ["integration patterns", "enterprise integration patterns", "event-driven architecture", "Apache Camel"]
image: /img/previews/patterns.png
---

A processing cannot finish now because it waits for an acknowledgment from a partner, for a date of effect, or for an answer from another domain. The business flow persists the wait, gives it a deadline, and decides in advance what happens when the deadline passes.

![A wait recorded by the flow, closed by the awaited fact or acted on at its deadline](/img/diagrams/16-wait-with-a-deadline.drawio.png)

## Context

![Without the pattern, the wait lives in memory, and a missing answer is never noticed](/img/diagrams/262-wait-context.drawio.png)

Many effects are not immediate. A price applies on the first of the month. A partner acknowledges a response within two hours, or does not. An extraction started in the ERP takes forty minutes. A naive layered model treats each processing as a call that starts and ends, and has no place for the time in between. That state ends up in memory or in a table no one watches, when it is kept at all.

The cost is rarely visible on the day the chain is built. It appears months later, when a partner stops acknowledging and no one notices, or when a deployment on the evening of the 31st loses every price planned for the next morning.

## Forces

- A wait held in memory is lost at the first restart, and flows are restarted at every deployment.
- A wait without a deadline becomes a process that never ends, and no one knows it exists.
- Whether to retry or cancel at expiry is a business decision, which a technical component cannot take.
- The awaited fact can arrive twice, or only after the deadline, when the action at expiry has already run.
- The awaited fact can be cancelled before it happens, such as a future price withdrawn.
- Some waits last minutes, others weeks, and they must survive changes of the flow's code.

## Solution

1. The **business flow** that carries the process persists the wait: what it waits for, its correlation identifier, its deadline and the action at expiry.
2. When the awaited fact arrives (an event, an acknowledgment file read by an entry), the flow finds the wait by its correlation identifier, resumes the process and closes the wait.
3. When the deadline passes, the flow runs the action at expiry and alerts the business owner. The deadline is checked by the flow itself, from its persisted waits, so that a restart does not lose it.
4. A cancellation of the awaited fact removes the wait, and the removal is recorded.
5. A fact that arrives for a closed or expired wait is recorded and reported, never silently dropped.
6. The waits in progress are listed with their age, so that the oldest can be seen.

A wait record holds at least the following.

| Field | Example |
|---|---|
| Correlation identifier | Order response 4711 |
| Awaited fact | Acknowledgment from the distributor |
| Created | 14:00 |
| Deadline | 16:00 |
| Action at expiry | Alert sales administration, plan a resend |
| Chain identifier | The chain that sent the response ([F3](/principles/f-governance)) |
| Status | Open, closed, expired, cancelled |

![In the states of a wait, every way out is recorded](/img/diagrams/266-wait-states.drawio.png)

## Walking through it

![From 14:00 to 14:40, the wait is recorded first, then closed by the acknowledgment](/img/diagrams/263-wait-sequence.drawio.png)

At 14:00, `sales-flow` sends an order response for order 4711 through `cnx-distributor`.

1. Before handing the response to the connector, the flow records the wait: acknowledgment of response 4711, deadline 16:00, then alert and resend. Recording the wait first means a crash between the two steps leaves a wait without a sent response, which the expiry will catch, rather than a sent response with no wait.
2. At 14:40 the distributor drops its acknowledgment. `edi-gateway` reads it, checks it and publishes an acknowledgment event with the reference of response 4711.
3. `sales-flow` receives the event and finds the open wait. It closes the wait and marks the order as acknowledged.

On another day, no acknowledgment comes.

![At 16:00, with no acknowledgment, the wait expires and its action runs](/img/diagrams/264-wait-expiry.drawio.png)

4. At 16:00 the flow finds the wait past its deadline. It marks it expired, alerts sales administration and plans a resend through the connector, with a new wait.
5. At 16:20 the late acknowledgment of the first response arrives. The flow finds an expired wait for it, records that the response was received, and reports the late arrival so that the resend can be cancelled if it has not left yet.

## Variants

![Four kinds of wait, with what is awaited and what runs at expiry](/img/diagrams/265-wait-kinds.drawio.png)

| Kind of wait | Awaited fact | Typical deadline | Typical action at expiry |
|---|---|---|---|
| Acknowledgment | A partner confirms receipt | Hours | Alert, then resend |
| Date of effect | A date arrives (a price, a contract term) | Days to weeks | The fact itself (apply the price) |
| Result of a long operation | A completion event ([command and event pair](/patterns/command-event-pair)) | Minutes to hours | Alert, then check the operation's status |
| Answer from another domain | An event from another business flow | Minutes to days | Alert the owner, cancel or escalate |

For a date of effect, reaching the deadline is the normal outcome, since the wait expires on purpose and its action applies the change. The record is the same; only the action differs.

## Failure modes

| What fails | What the pattern does | What a reviewer checks |
|---|---|---|
| The flow restarts while waits are open | Waits are persisted and reloaded | No wait held only in memory ([E5](/principles/e-reliability)) |
| The awaited fact never comes | The deadline passes and the action runs | Every wait has a deadline and an action |
| The awaited fact comes twice | The second occurrence finds a closed wait and is recorded | Closing a wait is idempotent ([E1](/principles/e-reliability)) |
| The fact arrives after expiry | It is recorded and reported | Late arrivals are visible, never dropped ([E3](/principles/e-reliability)) |
| The awaited fact is cancelled | The wait is removed, with a trace | Cancellation events are handled by the same flow |
| The flow's code changes during a long wait | The wait format is versioned with the flow | Waits older than a deployment are tested in the release |

## Principles applied

| Principle | How |
|---|---|
| [E5](/principles/e-reliability) | The wait is persisted by the flow, with a deadline and an action at expiry |
| [D1](/principles/d-triggering) | The date of effect belongs to the business flow, never to a connector |
| [F3](/principles/f-governance) | The wait carries the identifier of its chain |
| [E3](/principles/e-reliability) | An expired wait raises an alert instead of disappearing |
| [E1](/principles/e-reliability) | Closing a wait twice has the effect of closing it once |

## Consequences

Every suspended processing can be found and explained. The inventory of waits becomes a health indicator of the chains. A growing number of old waits shows a partner or a domain that no longer answers, often days before anyone complains.

The flow becomes stateful, which has a cost. It needs a store for its waits and a check of deadlines that survives restarts. When the format of a wait changes, open waits must be migrated. Long waits make deployments more delicate, since a wait recorded by version 3 of the flow may be resumed by version 5.

## When not to use it

- When the answer comes within the same synchronous call, within its timeout. There is nothing to persist.
- When the awaited fact is the business of another domain and the current flow does not need to know whether it happened. Publishing the event is enough; choreography between domains does not require each publisher to wait for each reaction.
- When the wait is purely technical (a retry delay inside a connector). It belongs to the connector's retry policy, and is short by design.

## How to verify

- An inventory of the waits in progress, with their age, available to the owner of each flow.
- No wait without a deadline and an action; a design review rejects a wait whose action at expiry is "nothing".
- A test restarts the flow with open waits and checks that they expire or close as planned.
- A test delivers the awaited fact twice, and once after the deadline.

## Related patterns

![How this pattern connects to the others](/img/diagrams/267-wait-related.drawio.png)

In Enterprise Integration Patterns (Hohpe and Woolf), the Process Manager keeps the state of a process between messages; the persisted wait is the part of that state that concerns time. A Correlation Identifier, from the same catalogue, is what lets the flow match the awaited fact to its wait. RMIA adds the rule that a wait always has a deadline, an action at expiry and an owner.

## Example

After sending its order response to a distributor, the sales flow waits for the acknowledgment for two hours at most. If it has not arrived, an alert goes to sales administration and a new sending is planned. See [EDI orders from a distributor](/case-studies/edi-orders-from-a-distributor). A future price is the same pattern with a date of effect, described in [ERP prices with an effective date](/case-studies/erp-prices-with-an-effective-date).

## See also

- [Command and event pair for long operations](/patterns/command-event-pair)
- [E · Reliability](/principles/e-reliability)
- [Business flows with Apache Camel](/reference-implementation/camel-business-flows)
