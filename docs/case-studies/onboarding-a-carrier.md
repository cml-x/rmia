---
title: Onboarding a New Carrier
sidebar_position: 7
description: "Adding a carrier's hourly tracking files with no new connector, through a new source in an existing entry, a reviewed schema and a declared outgoing path."
keywords: ["integration case study", "ERP integration", "EDI integration", "integration architecture"]
image: /img/previews/case-studies.png
---

Every hour, a new carrier sends a file of parcel tracking updates. In a well-divided estate, that costs little. No connector is added; the work comes down to one new source on an existing entry, built from a ready building block, and a schema review.

:::note[Reference scenario]
This case is one of the reference scenarios of the model.
:::

## The situation

Logistics has signed a new carrier, which once an hour drops a file of tracking updates on its own file server (parcel number, status, place, time), and customer service and the web shop both want to show where each parcel is.

| Element | Value in the scenario |
|---|---|
| Trigger | A file fetched every hour from the server of the carrier |
| Format | The own file format of the carrier |
| Published language | `ShipmentTracking`, a new schema of the logistics domain |
| Consumers | Customer service and the web shop, through events |

![A new carrier sends a file every hour, and two teams want to show where each parcel is](/img/diagrams/321-carrier-situation.drawio.png)

## What makes it difficult

- **Every carrier has its own format.** If the format of the carrier leaks past the entry, every consumer must learn it, and changing carrier means changing every consumer.
- **The file is fetched, not pushed.** Fetching at intervals looks like a schedule, and a schedule seems to belong to a business flow.
- **Credentials and network paths are sensitive.** Opening a path toward an external server, and holding its credentials, must stay under control.
- **The schema is new.** The first carrier sets the shape of `ShipmentTracking` for every carrier that follows.

![The format of the carrier stops at the entry](/img/diagrams/322-carrier-format-leak.drawio.png)

## The change

![A new carrier served by a new source in edi-gateway, through the outgoing gateway, with its credential in the vault and an absence watch](/img/diagrams/25-onboarding-a-carrier.drawio.png)

Partner files are already read by the EDI entry, so that is where the new source goes. It reuses the existing file-server building block, configured for the carrier's server, converts the carrier's format into `ShipmentTracking` and publishes `logistics.shipment.tracked`.

| What changes | What does not change |
|---|---|
| A new source in the entry, configured from an existing building block | No new connector |
| A translation from the carrier format to `ShipmentTracking` | No business flow changes for the translation |
| A new schema, reviewed once | The consumers of tracking events, once they read `ShipmentTracking` |
| A new outgoing network path and a new credential | The rules that govern both |

## Walking through the change

![The hourly fetch, from the credential to the event](/img/diagrams/323-carrier-sequence.drawio.png)

**Who owns the trigger.** The entry does, because the stimulus comes from outside ([D1](/principles/d-triggering)). An hourly fetch is mere technical pace, and no business flow polls the carrier's server.

**Translating once.** Nowhere but in the entry is the carrier's format known ([A2](/principles/a-separation-of-responsibilities)), so a second carrier on the same standard format becomes a new profile in the entry's configuration, with no new code.

**Defining the schema.** Since `ShipmentTracking` will serve every carrier, the design authority reviews it before publication. What does a status mean, which statuses exist, how does a carrier's status map to them? Those answers keep two carriers from giving one word two meanings, say "delivered" for a parcel left at a pickup point and for one handed to the customer.

**Opening the path.** Traffic toward the carrier's server leaves through the controlled outgoing gateway of the platform. The design authority decides to open that path and the platform team carries it out, while the carrier's credential sits in the vault, readable by the entry alone.

**Watching.** The file is declared with its window, and two silent working hours alert logistics.

![A second carrier with the same standard format is a new profile of the entry](/img/diagrams/324-carrier-second-profile.drawio.png)

## Design decisions

| Decision | Alternative set aside | Why |
|---|---|---|
| A new source in an existing entry | A new connector for the carrier | The carrier sends; it does not receive. What it sends belongs to an entry ([D1](/principles/d-triggering)) |
| An existing building block, configured | A new file-reading component written for this carrier | Reuse of a tested block; a new carrier is configuration |
| A new domain schema, reviewed | The format of the carrier published as is | Consumers must not depend on one carrier ([B2](/principles/b-contracts-and-data), [A1](/principles/a-separation-of-responsibilities)) |
| A credential readable by the entry only | A shared partner account | One identity per application, never shared |

![The carrier sends and receives nothing, so it gets a source in an entry](/img/diagrams/325-carrier-entry-or-connector.drawio.png)

## When something goes wrong

| Failure | What happens | Who is told |
|---|---|---|
| No file for two hours during working hours | The absence alert fires | Logistics team |
| A file is fetched twice | Its fingerprint is already known; it is ignored | — |
| A line has an unknown status | It is rejected with its reason; the other lines are published | Logistics team, in the batch report |
| The carrier changes its format | Only the translation in the entry changes; consumers see nothing | Owner of the entry |

![Two hours without a file raise an alert to the logistics team](/img/diagrams/326-carrier-absence.drawio.png)

## Governance applied

- There is no new connector. Only an input channel is added, built from an existing building block.
- The credential of the carrier is stored in the vault and readable by the entry only.
- The outgoing path toward the server of the carrier goes through the controlled gateway, a path decided by the design authority and carried out by the platform team.
- The new schema `ShipmentTracking` is reviewed by the design authority before publication ([F2](/principles/f-governance), since a new published language is one of the decisions that are not automated).

![Who decides what when a carrier is added](/img/diagrams/327-carrier-governance.drawio.png)

## Principles at work

| Principle | Where |
|---|---|
| [A2](/principles/a-separation-of-responsibilities) | The carrier format is translated in one place |
| [B2](/principles/b-contracts-and-data) | `ShipmentTracking` belongs to the logistics domain |
| [D1, D2, D3](/principles/d-triggering) | The fetch belongs to the entry, is declared and watched |
| [E2](/principles/e-reliability) | Lines in error are rejected one by one |
| [F1, F2](/principles/f-governance) | Declared path, credential and schema; review limited to what cannot be automated |

## See also

- [File ingestion by reference](/patterns/file-ingestion-by-reference)
- [Component boundaries per role](/model/component-boundaries)
