---
title: Single Access Point to a Core System
sidebar_position: 11
description: "Make a core system such as the ERP reachable through its connector only, with independent locks and an automatic proof that no other path exists."
keywords: ["integration patterns", "enterprise integration patterns", "event-driven architecture", "Apache Camel"]
image: /img/previews/patterns.png
---

Only its connectors reach a core system (most often the ERP). Independent locks enforce that rule, each held by a different party, and automatic tests keep trying to break it to prove it holds.

![Flows reach the ERP through its connectors only, behind independent locks, with a test that proves no other path exists](/img/diagrams/19-single-access.drawio.png)

## Context

![Without the pattern, a core system attracts direct accesses](/img/diagrams/283-single-access-context.drawio.png)

Over the years, a core system collects direct accesses, among them a database read for a campaign, an extraction tool, an old point-to-point link and a script written during an incident and never removed. Every one of them slips past quotas, credentials and contract. Over the years the system becomes harder to run, then nearly impossible to replace.

[A3](/principles/a-separation-of-responsibilities) states the rule, one access point per object of a system. Stating it is easy. Making it hold is another matter in an estate where new teams arrive every quarter, deadlines are tight, and whoever asks for direct access usually has a good reason.

## Forces

- A rule that is only written down is bypassed the first time it is urgent.
- A single lock can be undone by whoever controls it, often the same team that wants the access.
- A large system cannot be served by one connector, yet each of its objects must have one access point.
- The system has a finite capacity, which its connectors share and which its owner must be able to divide.
- Historical direct links exist and cannot be cut on day one.
- Tools that need data in bulk (reporting, data platforms) have real needs that the connector's operations may not cover.

## Solution

1. A large system is divided by domain into several connectors (sales, stock, finance); each object belongs to one of them only.
2. The connectors of the system share its capacity, split between them as quotas set by its owner.
3. Independent locks keep any other component from reaching the system. Each lock is owned by a different party, so that no single team can open a path alone.

| Lock | Effect | Owned by |
|---|---|---|
| Outgoing traffic closed by default | A component can only reach what is declared for it | Platform team |
| The system visible only to its connectors | Other components cannot even resolve its address | Platform team |
| A single named path out | Only the identity of the connector leaves toward the system | Network and security |
| Locks protected from change | Only the platform team can open a new path or remove a lock | Security, through access rights |
| The system itself closed | It accepts one source address and one integration account | Owner of the system |

4. An automatic test tries, regularly, to call the system from another component, and it passes when the call fails.
5. The traffic toward the system is watched, so that any source other than its connectors raises an alert.
6. Historical direct accesses are listed, each with an owner, a plan to move to the connector and a removal date. Until then they are derogations ([F6](/principles/f-governance)).
7. Bulk needs are served by events or by extractions run by the connector, never by a second door.

## Walking through it

![Had one of the five independent locks failed, the next still holds](/img/diagrams/284-single-access-locks.drawio.png)

Suppose a team building a campaign tool deploys a component that tries to read customer data straight from the ERP database.

1. Its outgoing traffic is closed by default, so the network rejects the connection before it leaves the namespace.
2. Had the team declared an exception in its own namespace, the ERP address would still not resolve, because the system is visible only to the namespace of its connectors.
3. Had the team found the IP address, the single path out would refuse a source that is not the identity of `cnx-erp-sales`.
4. Had the team tried to change these rules, the admission policies would refuse the change, because only the platform team may create such paths.
5. Had every other lock failed, the ERP's own firewall accepts one source address, and the database account of the integration is not the one the team holds.
6. The scheduled proof test, which makes the same attempt every hour from a test namespace, keeps passing. The traffic watch shows no new source.

Blocked, the team asks the design authority for the data. It gets the existing topic `erp.customer.changed`, consumed into a local copy; because the data is personal, the security team has a say.

![The need behind a refused access is served by an existing stream](/img/diagrams/287-single-access-request.drawio.png)

## Variants

![Where the locks sit, by kind of system](/img/diagrams/285-single-access-variants.drawio.png)

| Situation | How the pattern adapts |
|---|---|
| System hosted by a vendor (SaaS) | Locks on the system side are the vendor's: a dedicated integration account, IP allow-list, API quotas per client |
| System inside the same cluster | The locks are network policies and service identities; the system's own access control remains the last lock |
| Read-only replica for reporting | The replica is a second system, reached by its own connector or by a data platform, with its own owner and declaration |
| Very old system without access control | The locks around it carry the whole protection; the proof test is the only evidence |

## Failure modes

![The proof test passes when its call fails, and alerts when a lock has gone](/img/diagrams/286-single-access-proof.drawio.png)

| What fails | What the pattern does | What a reviewer checks |
|---|---|---|
| A team opens a path in its own namespace | The other locks still hold | Locks owned by different parties |
| A lock is removed by mistake | The proof test fails and alerts | Proof test scheduled, with an owner ([F2](/principles/f-governance)) |
| A historical access is forgotten | The traffic watch shows a source not declared | Observed map compared with declared accesses ([F4](/principles/f-governance)) |
| One connector uses all the capacity | Quotas per connector limit it | Quotas set by the system owner ([A4](/principles/a-separation-of-responsibilities)) |
| Two connectors expose the same object | Not allowed | Each object attached to one connector in the catalog |

## Principles applied

| Principle | How |
|---|---|
| [A3](/principles/a-separation-of-responsibilities) | One access point per object of the system |
| [A4](/principles/a-separation-of-responsibilities) | The owner of the system sets the quotas and approves each access |
| [F1](/principles/f-governance) | An access that is not declared cannot exist |
| [F2](/principles/f-governance) | The rule is checked by machines, continuously |
| [F4](/principles/f-governance) | Observed traffic is compared with the declared accesses |
| [F6](/principles/f-governance) | Historical accesses are derogations with an end date |

## Consequences

Whatever team turns up next, the system stays protected, and replacing it means rewriting its connectors and nothing else. Requests for direct access stop being negotiations. The locks refuse them; the design authority offers an alternative, usually a copy fed by events.

At any moment the owner can say who reaches the system, and with what share of its capacity.

Setup and discipline are the price. Five locks need five owners willing to keep them closed, and somebody must read the alerts of the proof test and the traffic watch. Teams used to direct access lose a shortcut; meeting their needs with events or extractions takes time from the connector's team. Expect the first months, while historical accesses are moved, to be the hardest.

## When not to use it

- For a system with a single consumer and no plan to replace it, the full chain of locks can be more than the risk justifies. The system's own access control and the declaration in the catalog may be enough, and the decision is recorded.
- For systems built to be shared, such as the event bus or an API gateway. They have their own access model.

## How to verify

- The proof test runs on a schedule and its last result is visible to the system owner.
- The list of sources observed toward the system matches the list of its connectors, plus the declared derogations.
- Each object of the system is attached to one connector in the catalog.
- Each lock has an owner, and a change to it goes through that owner.
- Historical accesses have removal dates, and the list shrinks.

## Related patterns

![How this pattern connects to the others](/img/diagrams/288-single-access-related.drawio.png)

The pattern applies defence in depth, the security practice of independent layers, to one architectural rule. Each connector is a Messaging Gateway in the sense of Enterprise Integration Patterns (Hohpe and Woolf), hiding the system's interface behind operations of the domain, and an Anti-Corruption Layer in the sense of Domain-Driven Design (Evans). RMIA adds the division by domain into several connectors, and the proof that no other path exists.

## Example

Marketing wants to query the ERP database for a campaign, and its deployment cannot even reach the ERP. Instead, the design authority proposes consuming `erp.customer.changed` into a local copy, with security consulted since the data is personal.

[A direct access request that was refused](/case-studies/refused-direct-access) tells the story. One way to build the five locks and the proof is on the [Kubernetes, GitOps and policies](/reference-implementation/kubernetes-gitops-and-policies) page.

## See also

- [Component boundaries per role](/model/component-boundaries)
- [Replacing the ERP](/case-studies/erp-replacement)
- [A · Separation of responsibilities](/principles/a-separation-of-responsibilities)
