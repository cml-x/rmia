---
title: Blind Spots of a Naive Layered Model
sidebar_position: 7
description: "What a plain three-layer integration model misses (schedules, files, data changes, waits, event loops) and the principles that cover each gap."
keywords: ["integration architecture", "layered integration model", "entries", "business flows", "connectors", "event bus"]
image: /img/previews/model.png
---

Draw three layers and you have quietly assumed that every flow starts with a request from outside and goes down to the systems. Scheduled, event-driven and file-based flows break that assumption, and in most information systems they outnumber the requests. Hence RMIA adds triggers, events, batches and waits to the layers.

![The naive model knows requests, and nothing of what starts without one](/img/diagrams/194-the-naive-model.drawio.png)

## Where the naive model comes from

![In a real estate, most flows start without anyone asking](/img/diagrams/195-inventory-of-a-real-estate.drawio.png)

Request and response are what the naive model is drawn from. A channel calls a process, which calls the systems; the answer goes back up. Three layers suffice for that picture (one facing the channels, one holding the process, one facing the systems), and for online requests it is accurate. Many reference architectures stop there.

Inventory a real estate and the story changes. Take a retailer, as an illustration. Web shop orders are requests, granted. Distributor orders arrive as files, though; invoices come out of a monthly close; prices change inside the ERP and must reach the stores; the warehouse reports shipments as events; and every night a reconciliation compares stocks. Most of these flows start without anyone asking. On all of them, a model that knows only requests is silent, and whatever it leaves unsaid, each team decides alone.

## The blind spots

| Initial principle | Blind spot | Consequence |
|---|---|---|
| Entries receive requests from outside | Without any request, a flow can start at a given hour, on an internal event, when a file is dropped, when the ERP changes | No one owns the trigger; scheduled jobs hide in the code |
| Dependencies only go downward | An event published by a connector is consumed by a flow, so data goes up | The rule looks broken while the architecture is sound; it confuses the direction of dependencies with the direction of data |
| One message is one unitary request | Files and scheduled processing carry batches of thousands of records | Nothing says how to handle a partial failure, a duplicate file or a file too large for a message |
| The connector only answers and publishes | To produce events, it must poll the ERP or capture its changes | The connector is also a trigger, which the model does not say |
| Errors are handled layer by layer | A flow that never starts produces no error, as with a file that never arrived or a blocked schedule | The absence of an event goes unnoticed |
| One service is one processing | An application often runs as several instances | A scheduled processing runs several times, a file is read twice |
| Outputs go to systems | A flow also sends files or messages to partners | The status of these outputs, connector or reversed entry, is not defined |
| Processing is immediate | Some effects must wait for a date, such as a price that applies on the first of the month | The waiting state has no owner |

For each blind spot below, a short scenario shows what goes wrong (the scenarios are illustrative).

### Triggers without an owner

![A schedule hidden in a connector, and the same schedule declared by its flow](/img/diagrams/196-triggers-without-an-owner.drawio.png)

Billing must close the month at 02:00 on the first day. With no place for that in the naive model, a developer puts a scheduled expression into `cnx-erp`, the only component that runs at night anyway. A year later, finance moves the close to the second working day. Into whose backlog does that change go? The ERP team's, who know nothing of billing, and the close runs once on the wrong day before anyone notices. [D1](/principles/d-triggering) gives the schedule to the billing flow, and [D2](/principles/d-triggering) declares it outside the code, where finance can see it.

### Data that goes up

![An event goes up and creates no dependency; a polling flow creates one](/img/diagrams/197-data-that-goes-up.drawio.png)

Reading that dependencies only go down, a reviewer objects to `cnx-erp` publishing `erp.item.changed` for `catalog-flow` to consume. So the team removes the event and has `catalog-flow` read the ERP every ten minutes instead, creating load on the ERP and a dependency that did not exist before. [C1](/principles/c-circulation) constrains synchronous calls only. An event creates no dependency from its publisher to its subscribers; the [layered overview](/model/layered-overview) gives the test that tells the two apart.

### Batches

![A file is carried by reference, and one bad line rejects one line](/img/diagrams/198-batches.drawio.png)

Four thousand order lines arrive in one distributor file, and one of them names an item that does not exist. Treated as one message, the file fails as a whole, and 3,999 good lines wait while someone hunts for the bad one. Next day the distributor sends the file again, and without a fingerprint it is processed twice. [C4](/principles/c-circulation) carries the file by reference, [E1](/principles/e-reliability) recognizes it when it comes back, and [E2](/principles/e-reliability) rejects the one line with its reason and processes the others.

### The connector as a trigger

![A change inside a system is detected by its connector](/img/diagrams/199-the-connector-as-a-trigger.drawio.png)

Buyers enter prices in the ERP. Nobody calls anything; the change happens inside the system, and something has to notice it and publish it. Since connectors in the naive model only answer, detection ends up in a flow that reads the ERP directly, behind the back of its connector. [D1](/principles/d-triggering) makes data changes the trigger of the connector, and [C5](/principles/c-circulation) keeps it from republishing the changes it wrote itself.

### Silent absence

![A file that never comes produces no error; a deadline turns it into an alert](/img/diagrams/200-silent-absence.drawio.png)

After a change on its side, a partner stops sending its daily file. Nothing fails, because nothing runs. Three days pass before a customer asks why their orders never arrived. Every layer handles errors; none of them can see an absence. [D3](/principles/d-triggering) gives each expected trigger a deadline and turns the absence into an alert to the business owner.

### Several instances

![Three instances, one trigger, one processing](/img/diagrams/201-several-instances.drawio.png)

For availability, a flow runs as three instances, and its schedule fires in each one. As a result the close runs three times, and wherever no idempotency key protects them, so do the invoices. [D4](/principles/d-triggering) requires one processing per trigger whatever the number of instances, and [E1](/principles/e-reliability) makes the processing safe to run again.

### Outputs to partners

![A partner that sends and receives has an entry and a connector](/img/diagrams/173-a-partner-that-sends-and-receives.drawio.png)

`sales-flow` has to send an order response back to the distributor. Entries take what comes from outside, connectors face systems, and a partner that receives fits neither box. Teams improvise. Before long the same partner has credentials and formats spread over three components. The [anatomy of an integration chain](/model/integration-chain-anatomy) settles it. A partner that receives is reached through a connector, and a partner that sends through an entry.

### Effects at a date

![Between the entry of a price and its date, the wait has an owner](/img/diagrams/202-effects-at-a-date.drawio.png)

Entered on the 12th, a price applies on the 1st of the next month. Where is it in between? In an ERP table, in a scheduled job, in a buyer's memory. Should the 1st pass with nothing happening, nobody is told. [E5](/principles/e-reliability) makes the wait a persisted state of the business flow, with an owner, a deadline and an action when it passes.

## What RMIA changes

![RMIA keeps the roles and adds a second axis](/img/diagrams/203-the-second-axis.drawio.png)

RMIA's correction separates two questions the naive model confused, namely what triggers a flow and what each component does.

| Blind spot | Answer in RMIA |
|---|---|
| Triggers without an owner | [D1](/principles/d-triggering) gives each trigger to a role, [D2](/principles/d-triggering) declares it |
| Data that goes up | [C1](/principles/c-circulation) constrains synchronous calls only; events circulate in every direction |
| Batches | [C4](/principles/c-circulation) carries them by reference, [E2](/principles/e-reliability) tolerates partial failure |
| The connector as a trigger | The connector owns data changes in its system ([D1](/principles/d-triggering)), without republishing its own writes ([C5](/principles/c-circulation)) |
| Silent absence | [D3](/principles/d-triggering) turns an absence into an alert |
| Several instances | [D4](/principles/d-triggering) requires one execution per trigger |
| Outputs to partners | A partner that receives has a connector ([anatomy of an integration chain](/model/integration-chain-anatomy)) |
| Effects at a date | [E5](/principles/e-reliability) gives a wait an owner and a deadline |

Nothing is taken away from the naive roles; they survive unchanged. RMIA adds a second axis, which asks of every chain what starts it, who owns that start, what it carries, and what happens when it does not come. The [anatomy of an integration chain](/model/integration-chain-anatomy) describes that axis, and the [D](/principles/d-triggering) and [E](/principles/e-reliability) families turn it into rules.

## See also

- [Layered overview of the model](/model/layered-overview)
- [ERP prices with an effective date](/case-studies/erp-prices-with-an-effective-date)
- [Monthly billing close](/case-studies/monthly-billing-close)
- [EDI orders from a distributor](/case-studies/edi-orders-from-a-distributor)
