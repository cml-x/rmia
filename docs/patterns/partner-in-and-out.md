---
title: A Partner That Sends and Receives
sidebar_position: 10
description: "Integrate a partner that both sends and receives with an entry for what comes in and a connector for what goes out, each with its own contract."
keywords: ["integration patterns", "enterprise integration patterns", "event-driven architecture", "Apache Camel"]
image: /img/previews/patterns.png
---

Most partners talk in both directions. A distributor sends orders and gets order responses back; a carrier is handed shipments and returns tracking updates. Such a partner gets two components (an entry for what it sends, a connector for what it is sent) and two contracts.

![One partner served by two components, an entry for what it sends and a connector for what it receives](/img/diagrams/18-partner-in-and-out.drawio.png)

## Context

![Without the pattern, one component mixes two directions and two sets of credentials](/img/diagrams/276-partner-context.drawio.png)

For the model, a partner is a system like the ERP or the warehouse. It sits outside the integration estate, with formats, opening hours and an owner of its own. Whatever it sends is an external stimulus, so an entry owns it ([D1](/principles/d-triggering)). Whatever it receives is an effect on a system, and effects are produced by connectors.

Teams usually start with one "partner component". Why not, when one team owns the relationship and one person knows the formats? Because that component then mixes two triggers, two directions and two sets of credentials, and each change made for one direction is a risk for the other.

## Forces

- The two directions change at different times. A new message type is received one year, the response format changes the next.
- Credentials to read from the partner and to write to it are not the same, and should not be readable by the same component.
- The incoming direction must validate and reject; the outgoing direction must protect the partner (quotas, retries, delivery windows). These are different jobs.
- The same team often runs both, which makes a single component tempting.
- Some exchanges are a request and its answer (an order and its response, a response and its acknowledgment), and the link between them is a business matter.

## Solution

1. An **entry** receives what the partner sends, translates it into the published language and rejects what is invalid. It owns the trigger, whether that is the file dropped, the message received or the file fetched at intervals.
2. A **connector** sends to the partner what the flows produce, translating from the published language into the format of the partner. It is the only component that writes to the partner.
3. The two have separate contracts, separate credentials and separate declarations in the catalog, even when one team owns both.
4. A process that sends and expects an answer, such as an order response and its acknowledgment, is held by the **business flow**, with a wait ([wait with an owner and a deadline](/patterns/wait-with-a-deadline)).
5. Partner-specific settings (addresses, schedules, format variants) are configuration of the entry or of the connector. A new partner with a standard format is a new profile, never new code.

| Concern | Entry (incoming) | Connector (outgoing) |
|---|---|---|
| Trigger | The partner's file, message or call | An event or a call from a business flow |
| Translation | Partner format to published language | Published language to partner format |
| Errors | Rejects to the partner, with the reason | Retries technical failures, then reports to the flow |
| Credentials | Read access on the partner's channel | Write access on the partner's channel |
| Contract | What the organization accepts from the partner | What the organization sends to the partner |

![With two components and two accounts, neither can act in the other direction](/img/diagrams/278-partner-credentials.drawio.png)

## Walking through it

![In an EDI exchange, the entry only reads and the connector only writes](/img/diagrams/277-partner-sequence.drawio.png)

Take a distributor that exchanges orders by EDI, through files dropped on a file server.

1. The distributor drops an ORDERS file. `edi-gateway` detects a complete file, rejects it if it was already received, validates it, and publishes one "order received" event per order in the published language of the sales domain.
2. `sales-flow` creates each order through `cnx-erp` and decides the response: accepted, partly accepted, refused.
3. `sales-flow` publishes the response. `cnx-distributor` translates it into an ORDRSP message and drops it on the distributor's server with its own write account.
4. Before the response leaves, `sales-flow` records a wait for the acknowledgment, with a deadline of two hours.
5. The distributor drops an acknowledgment file. `edi-gateway` reads it with the same read account as the orders and publishes an acknowledgment event. `sales-flow` closes the wait.

At no point does the entry write to the distributor. The connector, for its part, never reads from it. So when the distributor moves its server, two profiles change (one per component) and no code does.

## Variants

![Four situations, the same two roles](/img/diagrams/279-partner-variants.drawio.png)

| Situation | What changes |
|---|---|
| The partner calls an API of the organization | The entry is exposed through the gateway with its own channel and quotas |
| The organization calls the partner's API | The connector calls it, with the partner's quotas and delivery windows |
| Several partners share a standard format | One entry and one connector, with one profile per partner |
| A partner with a specific format | Its own entry or connector, or its own translation in a shared one ([A2](/principles/a-separation-of-responsibilities)) |
| The partner only sends, or only receives | One of the two components, and nothing else |

## Failure modes

![A partner that stops sending produces no error, and the absence alert says so](/img/diagrams/280-partner-absence.drawio.png)

| What fails | What the pattern does | What a reviewer checks |
|---|---|---|
| A partner file is invalid | The entry rejects it to the partner with the faulty line | Rejection policy in the contract of the entry ([E4](/principles/e-reliability)) |
| The partner's server is down for sending | The connector retries, then reports to the flow | Retries in the connector only |
| The acknowledgment never comes | The wait expires and its action runs | Wait with a deadline in the flow ([E5](/principles/e-reliability)) |
| The partner stops sending | The absence alert of the entry fires | Absence window declared for the entry ([D3](/principles/d-triggering)) |
| A component holds both credentials | Not allowed | Secrets readable by one component each, checked by policy |

## Principles applied

| Principle | How |
|---|---|
| [A2](/principles/a-separation-of-responsibilities) | Each format and direction is translated in one place |
| [A3](/principles/a-separation-of-responsibilities) | The partner is reached, as a system, through its connector only |
| [D1](/principles/d-triggering) | What the partner sends belongs to the entry |
| [E5](/principles/e-reliability) | The awaited answer is a wait of the flow |
| [B1](/principles/b-contracts-and-data) | Each direction has its own contract |
| [A4](/principles/a-separation-of-responsibilities) | Both components have a named owner, possibly the same team |

## Consequences

Each direction can now change on its own schedule. Credentials follow the same split. The read account is visible to the entry alone, the write account to the connector alone, and a leak on one side leaves the other closed. As for the link between an ORDERS message and its ORDRSP, it lives in `sales-flow`, where an analyst can read it and a developer can change it. It costs one more component to declare and run, and two contracts to maintain. Heavy, for a partner that exchanges two message types and has not changed them in years. Q1 of [Limits, trade-offs and open questions](/model/limits-and-open-questions) discusses when a lighter setup is acceptable.

## When not to use it

- When the partner only sends, or only receives. One component is enough.
- When the "partner" is an internal application of another department. It is a system like any other, with a connector, and possibly an entry if it calls in.
- When the exchange is a single synchronous call that the organization makes and the partner answers. The answer is part of the connector's call, and no entry is needed.

## How to verify

- In the catalog, each partner appears with its entry or its connector, or with both. Each of them has its contract and its owner.
- No component holds both the read and the write credentials of a partner.
- A change of the partner's response format changes the connector only, proved by the entry's tests passing unchanged.
- Requests that expect an answer have a wait in the flow, with a deadline.

## Related patterns

![How this pattern connects to the others](/img/diagrams/281-partner-related.drawio.png)

Readers of Enterprise Integration Patterns (Hohpe and Woolf) will recognize two Channel Adapters, one per direction. Their translation keeps the partner's model out of the organization's domain, which Domain-Driven Design (Evans) calls an Anti-Corruption Layer. What RMIA adds is a placement rule under which two directions make two components, each with its own trigger, contract and credentials.

## Example

[EDI orders from a distributor](/case-studies/edi-orders-from-a-distributor) tells the full story. In it, `edi-gateway` reads the order files, `cnx-distributor` builds and drops the responses, and `sales-flow` sits between them, creating the orders and waiting for the acknowledgment. Later, a carrier sending tracking files reused that same entry with one new profile ([onboarding a new carrier](/case-studies/onboarding-a-carrier)).

## See also

- [Anatomy of an integration chain](/model/integration-chain-anatomy)
- [File ingestion by reference](/patterns/file-ingestion-by-reference)
- [Entries with Apache Camel](/reference-implementation/camel-entries)
