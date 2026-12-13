---
title: Layered Overview of the Model
sidebar_position: 1
description: "The three roles of the integration model, entries, business flows and connectors, the event bus, and the single direction synchronous calls follow."
keywords: ["integration architecture", "layered integration model", "entries", "business flows", "connectors", "event bus"]
image: /img/previews/model.png
---

The model divides integration work between three roles. Entries and connectors adapt external formats, and the business flow sees none of them. An event bus links the components asynchronously and belongs to no role. This page explains what each role protects and how data and calls may move between them, then lists the misreadings that most often lead to a design that looks conformant and is not.

![Entries at the top, business flows in the middle, connectors at the bottom, in front of the systems; beside them a Kafka cluster with one topic per stream](/img/diagrams/01-layered-model.drawio.png)

## Why three roles

![Two adapters, two directions of trust](/img/diagrams/174-two-directions-of-trust.drawio.png)

Each role exists because it absorbs one kind of change that the others must never see. An integration estate lives for years. In that time partners change their formats and systems are upgraded or replaced, while business rules move every quarter. The three roles keep these three kinds of change apart, so that each lands in one place.

| Role | What it protects | The change it absorbs | What it hands on |
|---|---|---|---|
| Entry | The rest of the estate, from the format and the behavior of one emitter | A partner or a channel changes its format, its protocol or its schedule | Commands, documents and events in the published language of a domain |
| Business flow | The coherence of one business process | A business rule changes, such as a check, an order of steps, a deadline or a compensation | Calls to connectors, events, waits |
| Connector | One system, from load, misuse and direct access | The system is upgraded, reconfigured or replaced | Answers and events in the published language |

A role is a responsibility, and it says nothing about deployment. One role can be realized by several deployable components (a large system has several connectors), and the model never asks a component to hold two roles. The rules that divide each role into components are in [component boundaries per role](/model/component-boundaries).

Entries and connectors are both adapters, which means they translate between an external format and a published language. They sit on opposite sides for a reason. An entry faces an emitter the organization does not control and must defend against it, so it validates, rejects, and decides nothing. A connector faces a system the organization depends on and must protect it. It applies quotas, retries technical errors, and decides nothing either. Neither can be merged into the other without mixing the two directions of trust.

## The event bus, a channel without a role

![The bus decouples those who publish from those who subscribe](/img/diagrams/175-the-event-bus.drawio.png)

The bus carries events and documents between components. It holds no business logic, and it neither translates a format nor owns a trigger. Its job is to decouple those who publish from those who subscribe. The publisher does not know who reads, and a subscriber can be added without any change on the side of the publisher.

For that, a bus must offer a few guarantees, which the model states without naming a product.

| Guarantee | Why the model needs it |
|---|---|
| Durability | An event accepted by the bus survives the failure of its subscribers ([E3](/principles/e-reliability)) |
| Order per key | Two changes of the same object are read in the order they were published ([C3](/principles/c-circulation)) |
| Replay | A subscriber can read again from a position, to recover or to initialize a copy ([E1](/principles/e-reliability)) |
| Access per producer and per subscriber | Each stream has one producer, and each reader is declared and approved ([B4](/principles/b-contracts-and-data), [A4](/principles/a-separation-of-responsibilities)) |

Large documents do not travel on the bus. They are stored aside, and the event carries their reference and their fingerprint ([C4](/principles/c-circulation)).

## Two rules of circulation

**Synchronous calls follow one direction**: entry → business flow → connector → system ([C1](/principles/c-circulation)). A connector never calls a flow, a flow never calls another flow, an entry never calls a connector, and a connector never calls another connector.

**Events circulate in every direction through the bus.** Only connectors reach the systems. Flows read reference data on the bus, through local copies, instead of reading it in the systems of record ([C2](/principles/c-circulation)).

![The arcs allowed for synchronous calls, and the arcs forbidden](/img/diagrams/02-synchronous-direction.drawio.png)

The first rule keeps the graph of synchronous dependencies free of cycles and limited in depth. A chain has at most three synchronous hops before it reaches a system, so its total delay can be calculated, and a slow system can slow down only the chains that call it. The second rule moves everything else off that path. What can wait goes through the bus, where a slow subscriber delays itself and no one else.

## What each layer knows

![Each role knows one external format at most](/img/diagrams/176-what-each-layer-knows.drawio.png)

| Layer | Knows | Never knows |
|---|---|---|
| Entries | The format of one emitter, the published language of the domain | A business rule, the format of a system |
| Business flows | Published languages, the rules of a process | An external format, the technology of a system |
| Connectors | The format and the limits of one system, the published language | A business rule, another connector |

A flow may translate between the published languages of two domains when it consumes the language of another domain. That translation is allowed because the separation of [A1](/principles/a-separation-of-responsibilities) concerns external formats only ([B2](/principles/b-contracts-and-data)).

## Direction of dependencies and direction of data

An event published by a connector and consumed by a flow carries data upward. That does not break the rule, which constrains synchronous dependencies, and the connector does not know who subscribes. Confusing the direction of dependencies with the direction of data is the first of the [blind spots of a naive layered model](/model/blind-spots-of-naive-layering).

![A synchronous call goes down from the flow to the connector; an event goes up from the connector to the flow through the Kafka topic erp.item.changed, and the connector does not know who reads it](/img/diagrams/08-dependencies-and-data.drawio.png)

A simple test is to remove the subscriber and see whether the publisher must change. If it does not, there is no dependency from the publisher to the subscriber, whatever the direction of the data.

## A chain from end to end

![The capture of a web order takes three synchronous hops and one event](/img/diagrams/177-a-chain-from-end-to-end.drawio.png)

The capture of a web order shows the roles at work. The names are those used in the [web order capture](/case-studies/web-order-capture) case study.

1. `web-api` receives the basket from the web shop, rejects it with a reason if it is invalid, creates the correlation identifier and translates the basket into an Order of the published language of sales.
2. `sales-flow` applies the rule of order capture. It calls `cnx-erp` synchronously to read the stock, then to create the order with an idempotency key.
3. `cnx-erp` reaches the ERP within the quota granted to sales, retries a technical error once, and answers in the published language.
4. `sales-flow` publishes `sales.order.created` on the bus and answers the web shop.
5. `cnx-wms` consumes the event and creates the preparation in the warehouse system at its own pace. If the warehouse system is down, the event waits on the bus and sales go on.

Three synchronous hops serve the customer, who cannot be answered without the stock and the order. The warehouse is reached by an event, because the customer does not wait for it. Every component in the chain carries the same correlation identifier ([F3](/principles/f-governance)).

## Common misreadings

![The bus is a channel beside the roles, never a fourth layer](/img/diagrams/178-the-bus-is-not-a-layer.drawio.png)

| Misreading | What the model says |
|---|---|
| The bus is a fourth layer, between flows and connectors | The bus is a channel used by every role. It carries no logic and makes no decision |
| An entry is an API gateway | An entry is a component with a contract and an owner. A gateway may route traffic to entries; it does not translate formats or hold a published language |
| A connector only answers calls | A connector also publishes the changes of its system and owns that trigger ([D1](/principles/d-triggering)) |
| A business flow must be a workflow engine | A business flow is a role. It may be a few routes or a long-running process, depending on the process it carries |
| Three layers mean three teams or three deployments | Roles divide responsibility. Teams and deployments follow the boundaries of each role, set by domain, emitter and system |
| The published language is one enterprise-wide model | There is one published language per domain ([B2](/principles/b-contracts-and-data)); the common model is the set of them |
| Events are only for notifications | Events carry the complete state of the object they describe ([C3](/principles/c-circulation)) |

## What the model leaves open

![The model fixes responsibilities; each implementation proves how it meets them](/img/diagrams/179-what-the-model-leaves-open.drawio.png)

The model fixes roles, directions and responsibilities. Each implementation chooses the number of components and the products, as well as the way components are packaged and deployed. Each implementation shows, principle by principle, how it satisfies the model ([F5](/principles/f-governance)); the [reference implementation](/reference-implementation) is one such demonstration.

## See also

- [Vocabulary of the model](/model/vocabulary)
- [Anatomy of an integration chain](/model/integration-chain-anatomy)
- [A · Separation of responsibilities](/principles/a-separation-of-responsibilities)
- [C · Circulation](/principles/c-circulation)
