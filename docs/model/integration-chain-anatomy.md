---
title: Anatomy of an Integration Chain
sidebar_position: 4
description: "The steps every integration chain follows from trigger to effect, and the role that owns each of the five kinds of trigger."
keywords: ["integration architecture", "layered integration model", "entries", "business flows", "connectors", "event bus"]
image: /img/previews/model.png
---

Whatever starts it, an integration chain runs through the same sequence of trigger, acquisition, translation, decision and effect, with observation throughout. Adapters translate, the business flow decides, and each trigger belongs to a defined role. For every step, this page says what can go wrong and who answers for it; after that come the five kinds of trigger, and the cases where their owner is not obvious.

![Four external triggers reach the entry, the business flow and the connector; the fifth, the event, is born in a Kafka topic](/img/diagrams/03-integration-chain-anatomy.drawio.png)

Four of the triggers come from outside the components, and the diagram shows them. A fifth, the event, is born on a Kafka topic and starts whatever subscribes to it.

## The steps of a chain

![Along the steps of a chain, translation and decision never share a component](/img/diagrams/168-steps-of-a-chain.drawio.png)

| Step | What happens | Where | What can go wrong | Principles |
|---|---|---|---|---|
| Trigger | A request, a file, a date, an event or a change in a system starts the chain | The role that owns the trigger | The trigger never comes, or comes twice, or runs once per instance | [D1 to D4](/principles/d-triggering) |
| Acquisition | The content is received and made safe, which means a complete file detected, a duplicate rejected, a document stored with its fingerprint | Entry, or connector for a data change | A partial file is read, a large file is pushed on the bus | [C4](/principles/c-circulation), [E1](/principles/e-reliability) |
| Translation | The external format becomes the published language of a domain, or the reverse | Entry, connector | Two components translate the same format and diverge; a rule slips into the translation | [A1](/principles/a-separation-of-responsibilities), [A2](/principles/a-separation-of-responsibilities) |
| Decision | The business rules of the process are applied (checks, order of steps, what to do when something is missing) | Business flow | A rule is spread across adapters, or a flow reads an external format | [A1](/principles/a-separation-of-responsibilities), [B2](/principles/b-contracts-and-data) |
| Effect | Something changes in a system, an event is published, a partner is sent a document, a wait is recorded | Connector, business flow | A write happens twice, a failure leaves half of a process done | [E1](/principles/e-reliability), [E4](/principles/e-reliability), [E5](/principles/e-reliability) |
| Observation | Every message carries the identifier of the chain; failures, rejections and absences are visible to an owner | Every component | An error is logged and forgotten; no one can say why an effect happened | [E3](/principles/e-reliability), [F3](/principles/f-governance) |

These steps are logical, not a timeline. One chain can go through them several times, as when `sales-flow` decides, calls `cnx-erp`, reads the answer and decides again. It can also stop between two steps to wait for a fact or a date, in which case the wait is a persisted state of the business flow, with a deadline ([E5](/principles/e-reliability)).

No component both translates and decides; that separation is the whole point of the anatomy. A partner changes its format? Only the translation moves, and the decision stays put. Change a rule instead, and the decision moves while no adapter is touched.

## The five triggers

![Each of the five triggers has an owner, and its absence is watched](/img/diagrams/169-the-five-triggers.drawio.png)

| Trigger | Typical example | Owner | Declared with | Absence watched as |
|---|---|---|---|---|
| Request | The web shop sends a confirmed basket | The entry of the channel | Operation, emitter, expected volume | A drop in volume below a threshold over a period |
| File | A distributor drops orders on a server several times a day | The entry of the emitter | Location, window, time zone, expected count | No file by the end of the window |
| Time | The monthly billing close at 02:00 on the first day | The business flow of the domain | Calendar, time zone, window agreed with the systems it loads | Not started a few minutes after the hour, or not finished by the end of the window |
| Event | `sales.order.created` starts the preparation in the warehouse | The subscribing component | Stream, consumer group, expected rate | No event over a period where some were expected |
| Data change | A buyer enters a future price in the ERP | The connector of the system | Objects watched, detection method, resume point | No change detected over a period where changes are normal |

Every trigger has an owner, and a declaration that lives outside the code ([D2](/principles/d-triggering)). From its expected rhythm, an absence becomes an alert ([D3](/principles/d-triggering)); and one trigger starts exactly one processing ([D4](/principles/d-triggering)). Usual owners are in the table. The rule behind them is [D1](/principles/d-triggering), by which a trigger belongs to whoever may legitimately want to change it.

## What each role receives, owns and produces

![What each role receives and what it produces](/img/diagrams/170-what-each-role-receives-and-produces.drawio.png)

| Role | Receives | Owns as a trigger | Produces |
|---|---|---|---|
| Entry | Requests and files from an external emitter | Request, file, including a file fetched from a partner at regular intervals | Commands, documents, events, in a published language |
| Business flow | Commands, documents, events | Time (a business schedule), event (a subscription) | Calls to connectors, events, waits |
| Connector | Synchronous calls from flows, commands addressed to it | A data change in its system | Answers, events, deliveries to its system |

Who owns a trigger is a principle in its own right, stated in [D1](/principles/d-triggering).

## Cases where the owner is not obvious

![In a nightly extraction, the date belongs to the flow and the way to extract to the connector](/img/diagrams/171-the-date-and-the-way-to-extract.drawio.png)

| Case | Owner | Why |
|---|---|---|
| The entry fetches a file from a partner every fifteen minutes | The entry | The frequency is a technical means of acquisition. The business does not decide it, and changing it touches no rule |
| A business flow needs a file every morning before 10:00 | The entry owns the acquisition; the flow owns nothing until the file arrives | The deadline of 10:00 is declared on the trigger of the entry, and its absence alerts the business owner |
| A hosted service pushes notifications when an object changes | The connector of that service | The emitter is a system the organization is a customer of, and the notification is a data change of that system ([Q7](/model/limits-and-open-questions)) |
| The ERP must be read every night to build an extraction | The business flow owns the schedule; the connector runs the extraction on command | The date belongs to the business. The way to extract belongs to the connector ([command and event pair](/patterns/command-event-pair)) |
| A price must apply on the first day of the next month | The business flow, through a wait | The data change is the connector's; the decision to apply it on a date is a business rule ([E5](/principles/e-reliability)) |

## A chain that crosses several domains

![One chain, three flows, no call between them](/img/diagrams/172-a-chain-across-domains.drawio.png)

From order to delivery to invoice, a process that crosses domains is still one integration chain, made of several business flows. Each domain runs its own, and they answer each other through events. `sales-flow` publishes `sales.order.created`; `logistics-flow` prepares and ships, then publishes the shipment; `billing-flow` invoices it. At no point does one flow call another ([C1](/principles/c-circulation)).

What keeps such a chain readable is one correlation identifier, created at the first trigger and carried by every message ([F3](/principles/f-governance)). Starting from any effect, an operator walks back to the order behind it, through each flow and connector it crossed. Is that enough once a chain spans five domains? That stays open, as question [Q5](/model/limits-and-open-questions).

## A partner that sends and receives

![A partner that sends and receives has an entry and a connector](/img/diagrams/173-a-partner-that-sends-and-receives.drawio.png)

Partners that both send and receive get two components, an entry for what they send and a connector for what they are sent. Two separate contracts, then, even when one team owns both. The [partner in and out](/patterns/partner-in-and-out) pattern details the case, and the [EDI orders from a distributor](/case-studies/edi-orders-from-a-distributor) case study shows it with a wait for an acknowledgment.

## See also

- [Layered overview of the model](/model/layered-overview)
- [D · Triggering](/principles/d-triggering)
- [Component boundaries per role](/model/component-boundaries)
- [Trigger typology and single execution](/reference-implementation/trigger-typology)
