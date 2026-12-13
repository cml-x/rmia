---
title: ERP Prices With an Effective Date
sidebar_position: 4
description: "Prices entered in the ERP for a future date, captured as events, activated at midnight by the pricing flow and reconciled every night across channels."
keywords: ["integration case study", "ERP integration", "EDI integration", "integration architecture"]
image: /img/previews/case-studies.png
---

Buyers enter in the ERP prices that apply at a future date. On that date, the web shop and the store tills must apply the new price together, with no gap between channels. The case combines a data change captured in a system, a wait until a date, a daily activation and a nightly reconciliation.

:::note[Reference scenario]
This case is one of the reference scenarios of the model. Times and thresholds are examples.
:::

## The situation

Prices are decided by buyers and entered in the ERP, often weeks in advance: "from the first of next month, this item costs 12.90". On that date, the web shop and the tills of every store must show and charge the new price. A gap between the web shop and a till is a customer complaint; a wrong price at the till can also be a legal issue.

| Element | Value in the scenario |
|---|---|
| Source of truth | The ERP, where buyers enter prices and their effective date |
| Consumers | The web catalog and the till system of the stores |
| Activation | Every day at midnight, in the time zone of the stores |
| Criticality | Class 1 at the time of activation |

![A price entered once must apply on every channel at the same moment](/img/diagrams/302-prices-situation.drawio.png)

## What makes it difficult

- **The change happens long before it applies.** The event "a price was entered" and the moment "the price applies" are weeks apart. Something must remember the price in between.
- **Choosing the applicable price is a business rule.** It is tempting to let the ERP connector publish only the prices of the day. The connector would then carry a business decision, and changing the rule would mean changing the connector.
- **A future price can be cancelled.** A buyer withdraws a price before its date; the withdrawal must undo the planned activation.
- **Order matters.** Two successive changes of the same item must be applied in the order they were made.
- **Asynchronous exchanges can drift.** An event lost or applied out of order leaves the web shop and the tills with different prices, and no error reports it.

![The price is entered weeks before it applies, and something must hold it in between](/img/diagrams/303-prices-weeks-apart.drawio.png)

## The chain, step by step

![A future price captured by cnx-erp, held by pricing-flow, activated at midnight and delivered to the web shop and the tills](/img/diagrams/22-erp-prices.drawio.png)

| Step | Role | Trigger | Message |
|---|---|---|---|
| 1. Detect the entry of a future price in the ERP | `cnx-erp` | Data change | Event `erp.price.planned`, full state and effective date |
| 2. Record the price as a wait | `pricing-flow` | Event | Persisted wait |
| 3. Every day at midnight, activate the prices whose date has come | `pricing-flow` | Time | Event `pricing.price.active`, key = item code |
| 4. Apply the price on the web shop | `catalog-flow` | Event | — |
| 5. Apply the price at the tills | `cnx-tills` | Event | Delivery to the till system |
| 6. Every night, compare ERP prices, published prices and till prices | `pricing-flow` | Time | Event `pricing.gap.detected` when there is a gap |

## Walking through the chain

![A planned price from its entry in the ERP to the nightly check](/img/diagrams/304-prices-sequence.drawio.png)

**Capturing.** The ERP connector watches the price table of the ERP, through its change log or by polling with a resume point. Each entry of a future price becomes an event with the complete state (item, price, currency, effective date). The connector makes no decision about when the price applies.

**Waiting.** The pricing flow records each planned price as a wait until its date. A cancellation in the ERP produces another event, and the flow removes the wait. The waits in progress can be listed, so on any day the flow can say which prices will change in the coming weeks.

**Activating.** Every night at midnight, the flow activates the prices whose date has come and publishes `pricing.price.active`, keyed by the item code so that two changes of the same item stay in order. The decision "which price applies today" lives here, in the domain that owns prices.

**Applying.** The catalog flow of the web shop and the till connector both subscribe to `pricing.price.active`. Neither calls the ERP; neither decides anything about prices. They apply what the pricing domain publishes.

**Reconciling.** Every night, the flow compares three lists: the prices of the day according to the ERP, the prices it published, and the prices the till system reports. A gap above the threshold raises `pricing.gap.detected` and an alert.

## Design decisions

| Decision | Alternative set aside | Why |
|---|---|---|
| The connector publishes every planned price | The connector publishes only the prices of the day | Choosing the applicable price is a business rule ([A1](/principles/a-separation-of-responsibilities), [D1](/principles/d-triggering)) |
| The pricing flow owns the activation | Each consumer activates prices on its own | One decision, made once, so that channels cannot disagree |
| The planned price is a persisted wait | The price is held in memory until its date | Weeks of waiting survive restarts and deployments ([E5](/principles/e-reliability)) |
| Events are keyed by item code | No key | Two changes of the same item are processed in order |
| Events carry the full price | A notification "price changed" | Consumers do not call the ERP back ([C3](/principles/c-circulation)) |
| A nightly reconciliation | Trusting the events | A lost event creates a silent gap ([E6](/principles/e-reliability)) |

![The connector publishes every planned price, and the pricing flow decides which one applies](/img/diagrams/305-prices-who-decides.drawio.png)

## When something goes wrong

| Failure | What happens | Who is told |
|---|---|---|
| Prices were planned for today and none was activated at 12:15 a.m. | The absence alert fires | On-call engineer of the pricing team |
| A price is cancelled before its date | A new event removes the wait; nothing is activated | — |
| The till system is down at midnight | Events wait on the bus and are applied when it returns; the reconciliation shows the gap until then | Till team |
| An event is lost | The nightly reconciliation detects the gap | Pricing team |
| Stores span several time zones | Activation is planned once per time zone, each declared | — |

![A lost event is caught by the nightly reconciliation](/img/diagrams/306-prices-lost-event.drawio.png)

## Governance applied

- The topic `pricing.price.active` has a single producer, the pricing flow. The web shop and the tills read it with the approval of its owner ([A4](/principles/a-separation-of-responsibilities), [B4](/principles/b-contracts-and-data)).
- The time zone of the activation is declared explicitly. When stores are in several time zones, activation is planned per time zone.
- An absence alert fires if prices were planned for the day and none was activated by 12:15 a.m. ([D3](/principles/d-triggering)).
- Criticality class 1 at the time of activation, because a wrong price at the till has an immediate customer and legal impact.

![Who owns what in the activation of prices](/img/diagrams/307-prices-governance.drawio.png)

## Principles at work

| Principle | Where |
|---|---|
| [A1](/principles/a-separation-of-responsibilities), [D1](/principles/d-triggering) | The applicable price is decided by the pricing flow, never by the connector |
| [B4](/principles/b-contracts-and-data) | One producer of active prices |
| [C3](/principles/c-circulation) | Events carry the full price and its date |
| [D3](/principles/d-triggering) | Absence alert after midnight |
| [E5](/principles/e-reliability) | Planned prices are waits with a date |
| [E6](/principles/e-reliability) | Nightly reconciliation of three lists |

## See also

- [Change capture at the connector](/patterns/change-capture-at-the-connector)
- [Wait with an owner and a deadline](/patterns/wait-with-a-deadline)
- [Scheduled run with a single execution](/patterns/scheduled-run-with-single-execution)
