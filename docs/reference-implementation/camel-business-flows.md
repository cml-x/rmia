---
title: Business Flows With Apache Camel
sidebar_position: 8
description: "Business flows with Apache Camel, from orchestration inside a domain and choreography between domains to compensation, naming and deployment."
keywords: ["Apache Camel", "Apache Kafka", "Kubernetes", "service mesh", "API gateway", "GitOps"]
image: /img/previews/reference-implementation.png
---

Capturing an order, synchronizing prices and reconciling stock at night are each one business flow. It holds the logic of that piece of work and nothing of the systems behind it. Replace the ERP with another product and `sales-flow` does not notice.

![Orchestration inside a domain, choreography between domains](/img/diagrams/36-camel-business-flows.drawio.png)

## Concepts

In orchestration, one flow drives the steps by calling connectors in a defined order. In choreography there is no conductor at all. Flows react to each other's events, and that is how domains talk. Camel itself is built on the vocabulary of the Enterprise Integration Patterns, which a flow uses daily (Content Enricher to complete a message, Content-Based Router to route it, Splitter and Aggregator to cut a batch and gather the results, Idempotent Consumer to ignore duplicates).

A last concept comes from databases. With no distributed transaction available, each step of a saga has an inverse action, a compensation, that undoes its effect when a later step fails.

## Orchestration inside a domain

Within its own domain, a flow orchestrates. Order capture goes through three connectors in a fixed order, to reserve the stock in the WMS, create the order in the ERP, then take the payment. The flow knows that sequence, and it knows the way back. Should the payment be refused, it releases the reservation and cancels the order. Undoing is a business decision too, so it lives in the flow ([E4](/principles/e-reliability)).

The gain is readability, with every step and every compensation in one route. Why stop at the domain border? A conductor driving the steps of other domains would have to know their rules.

![In orchestration inside a domain, the flow knows the steps and their inverse](/img/diagrams/395-flow-orchestration.drawio.png)

## Choreography between domains

Across domains, flows never call each other. `sales-flow` publishes `sales.order.created` and stops there. On their own subscriptions, `logistics-flow` prepares the shipment, the billing flow invoices and the loyalty flow credits points. None of them calls back, and `sales-flow` does not even know they exist.

| Between domains | Why |
|---|---|
| Events, never synchronous calls between flows | A flow → flow call would make one domain's availability depend on another's ([C1](/principles/c-circulation)) |
| Each domain translates the other's language explicitly | Logistics turns a sales `Order` into a logistics `Shipment` ([B2](/principles/b-contracts-and-data)) |
| Reference data read from a local copy | Prices, items and customers are kept in the flow, fed by events, instead of being read from the ERP each time ([C2](/principles/c-circulation)) |

There is a price. No single route shows the whole journey of an order across domains, and only the chain identifier and the traces ([F3](/principles/f-governance)) let someone follow it from the web shop to the invoice. Is that enough when a chain crosses five domains? [Q5](/model/limits-and-open-questions) leaves the question open.

![In choreography between domains, each flow reacts on its own subscription](/img/diagrams/396-flow-choreography.drawio.png)

## Rules

- A flow handles published-language schemas only, never the raw format of a system ([A1](/principles/a-separation-of-responsibilities)).
- It calls connectors only, never a system directly.
- No synchronous call between business flows, which communicate through Kafka events.
- Reference data is read from a local copy fed by Kafka, never from the ERP at each use.
- A flow is named after what it does for the business ("synchronize customers"), never after the systems it links ("SAP-Salesforce flow").
- Routes are named `flow.<domain>.<object>.<action>`, for example `flow.sales.order.create`.
- One application is deployed per business domain, such as `sales-flow` and `logistics-flow`.

## Inside a flow application

One application holds all the routes of a domain. They reach each other through `direct:` endpoints, calls inside the same JVM that [C1](/principles/c-circulation) does not concern. A typical domain application looks like this:

| Route | Trigger |
|---|---|
| `flow.sales.order.create` | Request from the web entry |
| `flow.sales.order.cancel` | Request from the customer service entry |
| `flow.sales.items.copy` | Event `erp.item.changed`, feeding the local copy |
| `flow.sales.orders.reconcile` | Time, for the nightly reconciliation with the ERP |

![Inside sales-flow, four routes and four triggers in one application](/img/diagrams/397-flow-application-routes.drawio.png)

## Waits and long processes

Some flows wait, for an acknowledgment, a date or the end of a long extraction. Such a wait is written to persistent storage with a deadline and an action at expiry ([E5](/principles/e-reliability)), never kept in memory, because the application will be restarted and redeployed many times before it ends. Two patterns give its forms, the [command and event pair](/patterns/command-event-pair) and the [wait with an owner and a deadline](/patterns/wait-with-a-deadline).

![A wait is recorded outside the memory of the application](/img/diagrams/398-flow-persisted-wait.drawio.png)

## See also

- [Compensation across the steps of a process](/patterns/compensation-across-steps)
- [Command and event pair for long operations](/patterns/command-event-pair)
- [Web order capture](/case-studies/web-order-capture)
