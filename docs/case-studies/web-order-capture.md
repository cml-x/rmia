---
title: Web Order Capture
sidebar_position: 5
description: "A web order confirmed synchronously against stock and the ERP, with the warehouse moved behind an event so its outages never stop sales."
keywords: ["integration case study", "ERP integration", "EDI integration", "integration architecture"]
image: /img/previews/case-studies.png
---

A customer clicks "confirm" on a basket. Before the page can answer, two things have to be true: the items are in stock, and the order exists in the ERP. Preparing the parcel comes later, in the warehouse, and nobody stares at a screen while it happens. This case draws the line between those two halves (synchronous where a person waits, asynchronous everywhere else) and shows what goes on each side of it.

:::note[Reference scenario]
This case is one of the reference scenarios of the model. The reference implementation gives the mechanisms named in the governance section.
:::

## The situation

Once confirmed, the basket leaves the web shop as a request. On the other end of that request sits a customer looking at a spinner. "Your order is confirmed" may only appear once stock is available and the ERP holds the order. What about the warehouse? Its system, the WMS, prepares the parcel afterwards and owes the customer no answer at all.

| Element | Value in the scenario |
|---|---|
| Trigger | A request from the web shop |
| Synchronous part | Stock check and order creation in the ERP |
| Asynchronous part | Preparation in the warehouse |
| Criticality | Class 1, with immediate alert, on-call and priority replay |

![The customer waits for the ERP and never for the warehouse](/img/diagrams/308-web-situation.drawio.png)

## What makes it difficult

Every call placed on the customer's path lengthens the wait on the confirmation page, so that path has to stay short.

Timeouts are the second trap. Suppose the ERP takes longer than usual to create the order and the caller, seeing no answer, sends the call again. Two orders now exist for one basket. Nothing in the web shop will notice.

Then there is the warehouse, which is not always up. Maintenance windows on a WMS are ordinary. Refusing orders during one would lose sales for a reason no customer cares about.

Last, the ERP operations involved are wanted well beyond the web shop. Stores check stock too, and so does customer service. If each of them called the ERP in its own way, the load and the coupling would grow with every new caller.

![A timeout retried as it is creates two orders](/img/diagrams/309-web-double-order.drawio.png)

## The chain, step by step

![A web order confirmed synchronously through web-api, sales-flow and cnx-erp, then prepared by the warehouse from an event](/img/diagrams/23-web-order-capture.drawio.png)

1. `web-api` validates the basket, creates the correlation identifier and translates the basket into an Order of the published language of the sales domain.
2. `sales-flow` calls `cnx-erp` synchronously to read the stock, then to create the order with an idempotency key.
3. `sales-flow` publishes `sales.order.created` and answers the customer.
4. `cnx-wms` consumes the event and creates the preparation in the WMS, at its own pace.

| Step | Mode | Why this mode |
|---|---|---|
| Stock check | Synchronous | The customer cannot be answered without it |
| Order creation | Synchronous, with idempotency key | The confirmation must state that the order exists |
| Preparation | Asynchronous | The customer does not wait for the warehouse |

## Walking through the chain

![Three synchronous hops for the customer, one event for the warehouse](/img/diagrams/310-web-sequence.drawio.png)

**At the entry.** `web-api` checks the basket's structure and mandatory fields; anything invalid goes back to the web shop with the reason attached. Here the correlation identifier is born, and it will travel with the order through every component down to the warehouse. Translation happens here as well, from the web shop's own format into the published language of sales.

**In the flow.** Order capture is a business rule, and `sales-flow` owns it, meaning which checks run, in what order and what happens when stock is short. Two calls go to `cnx-erp`. One reads the stock. The other creates the order and carries an idempotency key, so a call retried after a timeout gets back the order already created instead of a second one.

**At the connector.** Nothing else touches the ERP. `cnx-erp` enforces the quota granted to the sales flow, a maximum delay, and the single level of retries in the whole chain. Stock moves by the minute, so it is read live; slower data (a price list, say) may come from a cache whose lifetime is declared in the contract.

**After the answer.** With the order created, the flow publishes `sales.order.created` and replies to the customer. `cnx-wms` picks up the event and creates the preparation at whatever pace the WMS allows. Down for an hour? Then the event waits on the bus, and the order has been taken all the same.

## Design decisions

| Decision | Alternative set aside | Why |
|---|---|---|
| Synchronous for stock and creation only | Everything synchronous, including the warehouse | The customer would wait for the WMS, and a WMS outage would stop sales ([C2](/principles/c-circulation)) |
| Idempotency key on order creation | Retrying the call as is | A retry after a timeout would create a second order ([E1](/principles/e-reliability)) |
| Retries at the connector only | Retries at the entry, the flow and the connector | Three levels of retries multiply each other against the ERP ([E4](/principles/e-reliability)) |
| Delays decrease from the entry to the connector | One delay for the whole chain | The inner call must give up before the outer one, so that the error can be handled |
| The web shop reaches the ERP through the entry, the flow and the connector | A direct call from the web shop to the ERP | The ERP is protected whoever calls it ([A3](/principles/a-separation-of-responsibilities), [C1](/principles/c-circulation)) |

![Synchronous where the customer waits, an event everywhere else](/img/diagrams/311-web-sync-async.drawio.png)

## When something goes wrong

| Failure | What happens | Who is told |
|---|---|---|
| The basket is invalid | The entry rejects it to the web shop with the reason | The customer sees the reason |
| The stock is short | The flow applies the rule of the sales domain (refuse, offer a delay) | — |
| The ERP times out on creation | The connector retries once with the same key; then the flow answers the customer that the order could not be confirmed | On-call sales team |
| The WMS is down | Events wait on the bus; preparations are created when it returns | Warehouse team |
| An event fails in the WMS connector | It goes to the error queue of the domain, with an alert and a priority replay | Owner of the WMS connector |

![The WMS is down and the order is taken anyway](/img/diagrams/312-web-wms-down.drawio.png)

## Governance applied

- A change in the repository of `cnx-erp` adds the identity of `sales-flow` to the operations "read stock" and "create order". The owner of the ERP connector approves it ([A4](/principles/a-separation-of-responsibilities)).
- The sales team declares the topic `sales.order.created` and registers its schema. The warehouse team asks for read access, and the sales team approves.
- Criticality class 1, which means immediate alert, on-call and priority replay from the error queue of the sales domain.
- The catalog shows the full chain, from the web entry, the sales flow and the two ERP operations to the topic and its consumer.

![Who approves the accesses of the web order chain](/img/diagrams/313-web-governance.drawio.png)

## Principles at work

| Principle | Where |
|---|---|
| [C1](/principles/c-circulation) | Entry → flow → connector → ERP, and never back |
| [C2](/principles/c-circulation) | Synchronous only where the customer waits |
| [A3](/principles/a-separation-of-responsibilities) | The ERP is reached through its connector only |
| [E1](/principles/e-reliability) | Idempotency key on order creation |
| [E4](/principles/e-reliability) | Invalid input rejected by the entry, retries at the connector |
| [F3](/principles/f-governance) | The correlation identifier follows the order to the warehouse |

## See also

- [Synchronous request through an entry](/patterns/request-through-an-entry)
- [Single access point to a core system](/patterns/single-access-to-a-core-system)
