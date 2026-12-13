---
title: A Direct Access Request That Was Refused
sidebar_position: 8
description: "A team asks for direct access to the ERP database; the locks refuse it, and an existing event stream serves the need within the rules."
keywords: ["integration case study", "ERP integration", "EDI integration", "integration architecture"]
image: /img/previews/case-studies.png
---

Marketing wants to run its own queries against the ERP database to target a campaign. Nobody has to say no, because four locks refuse the connection first, and the need is met by another route within days. Governance working as intended looks like this. The shortest path to the data stays closed, and a better one is offered before the team starts looking for a way around.

:::note[Reference scenario]
This case is one of the reference scenarios of the model.
:::

## The situation

This campaign targets customers who bought a given range in the last six months. All of that sits in the ERP. To get at it, a marketing developer deploys a small service that opens a connection to the ERP database, using an account borrowed from an old reporting tool (an account nobody in marketing created, and nobody in the ERP team remembers granting).

![A small service reaches for the ERP database with a borrowed account](/img/diagrams/328-refused-situation.drawio.png)

## Why the request looks reasonable

- The data exists, in one place, and the query is simple.
- The campaign has a date, and the team is under pressure.
- "It is only a read" seems harmless to the ERP.

## Why it is refused

| Risk | What happens if the access is granted |
|---|---|
| Load | Campaign queries run on the production database of the ERP, at times no one planned |
| Coupling | The marketing service depends on the internal tables of the ERP; the next upgrade breaks it |
| Visibility | No one in the ERP team knows that marketing reads customer data |
| Personal data | Customer data leaves its domain without the security team being consulted |
| Precedent | The next team asks for the same, and the ERP becomes a shared database again |

Behind each line of that table is a broken principle. One access point per object goes first ([A3](/principles/a-separation-of-responsibilities)), then contracts over internals ([B1](/principles/b-contracts-and-data)), then the rule that an access is declared or does not exist ([F1](/principles/f-governance)).

![Five risks behind a read that looks harmless](/img/diagrams/329-refused-risks.drawio.png)

## What actually happens

![The direct connection of the marketing service is refused by the locks; marketing keeps a copy fed by erp.customer.changed](/img/diagrams/26-refused-direct-access.drawio.png)

**Four locks refuse first.** Deployment succeeds; the connection does not. Four independent mechanisms stand in the way. Outgoing traffic is closed by default. Only connectors can see the address of the ERP. The single path out toward it accepts one identity, that of `cnx-erp`. And the ERP itself accepts one source address and one integration account. As for the borrowed credentials, they belong to an old tool that the inventory of historical accesses had already listed for removal.

**An alternative comes from the design authority.** Why read the database when customer data already circulates? `cnx-erp` publishes `erp.customer.changed`, each event carrying the complete customer. Marketing can consume that stream and keep a local copy holding only the fields its targeting uses.

**Security is consulted.** Personal data is involved, so the owner of the stream waits for the security team before approving the read access. Security checks two things, the purpose of the campaign and the list of fields kept in the copy.

**Marketing gets its data.** From that copy, marketing selects its six months of buyers. On the ERP side, nothing new appears in the access logs.

![Four independent locks refuse the connection before anyone has to say no](/img/diagrams/330-refused-locks.drawio.png)

## Timeline

| Step | Who | Result |
|---|---|---|
| Deployment of a service that connects to the ERP database | Marketing | The connection is refused by the locks |
| Request to the design authority | Marketing | The need is stated as which customers, which fields and for when |
| Alternative proposed | Design authority | Consume `erp.customer.changed` and keep a local copy |
| Consultation | Security | Purpose checked; fields reduced to what targeting needs |
| Access approved | Owner of the stream | Read access, per application, recorded in the catalog |
| Removal of the borrowed account | ERP team | The historical access disappears from the inventory |

![From the refused connection to the approved access](/img/diagrams/331-refused-timeline.drawio.png)

## What made it fast

- The stream already existed and was in the catalog.
- The access request is a standard change, with a known approver.
- The locks are automatic, so no one had to discover the borrowed account by chance.

Teams that hear only no will look for another borrowed account. Offer them a working alternative within days and they stay inside the rule ([F2](/principles/f-governance)).

![A refusal that comes with a working alternative keeps teams inside the rule](/img/diagrams/332-refused-alternative.drawio.png)

![Three things were already in place when the request came](/img/diagrams/333-refused-fast.drawio.png)

## Principles at work

| Principle | Where |
|---|---|
| [A3](/principles/a-separation-of-responsibilities) | The ERP is reached through its connector only |
| [B1](/principles/b-contracts-and-data) | Marketing depends on a published stream, never on ERP tables |
| [B4](/principles/b-contracts-and-data) | The copy of marketing is derived and read-only |
| [C2](/principles/c-circulation) | Customer data circulates as events |
| [F1, F2, F4](/principles/f-governance) | Undeclared access refused by machines; historical accesses listed and removed |

## See also

- [Single access point to a core system](/patterns/single-access-to-a-core-system)
- [Shared item master](/case-studies/shared-item-master)
- [F · Governance](/principles/f-governance)
