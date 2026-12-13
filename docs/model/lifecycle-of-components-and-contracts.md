---
title: Lifecycle of Components and Contracts
sidebar_position: 6
description: "How integration components and their contracts are created, versioned, tested against their consumers and retired without breaking anyone."
keywords: ["integration architecture", "layered integration model", "entries", "business flows", "connectors", "event bus"]
image: /img/previews/model.png
---

Inside, a component may change as often as its team likes. What the organization governs is its contract. Every entry, business flow and connector is therefore run as a product, with an owner, a contract, a list of consumers, a backlog of requests and a service level.

What follows tracks one component and its contract from proposal to retirement. Along the way come the states of a contract version, the classification of changes (is removing a field ever harmless?), the coexistence of two versions, and the proof that nothing regressed.

![A contract is proposed, validated and published, then lives through minor versions for compatible changes, a new major version beside the old one for a breaking change, deprecation with measured use, and retirement](/img/diagrams/05-contract-lifecycle.drawio.png)

## A component managed as a product

![What a component managed as a product holds](/img/diagrams/186-a-component-as-a-product.drawio.png)

| A component has | What it holds | Why |
|---|---|---|
| An owner | A named team, with a business owner for business flows | Someone decides on its evolution and answers for it ([A4](/principles/a-separation-of-responsibilities)) |
| A contract | Operations, events, schemas, service level, error policy, each versioned | Consumers depend on the contract only ([B1](/principles/b-contracts-and-data)) |
| A list of consumers | Every approved access, by operation or stream, with its consumer | The owner knows whom a change affects, and use can be measured per consumer |
| A backlog | The requests of consumers, accepted, refused or redirected | Needs reach the owner instead of being met by a side path |
| A service level | Availability, delay, volume, support hours | Consumers know what they can rely on |

## The steps

![From the proposal to the retirement, each step leaves evidence in the catalog](/img/diagrams/187-the-steps-of-a-component.drawio.png)

1. **Propose.** The owner declares the component, its contract, its triggers and its dependencies ([F1](/principles/f-governance)).
2. **Validate.** The rules that can be automated are checked. The design authority steps in only for a new system, a new published language or a derogation ([F2](/principles/f-governance)).
3. **Publish.** The contract is published in the catalog with its version number.
4. **Evolve.** According to the table below.
5. **Retire.** A component or a version with no traffic observed over a defined period is retired, together with its accesses and its triggers ([F4](/principles/f-governance)).

Every step leaves evidence in the catalog. The proposal gives the owner, the role, the triggers with their windows and the dependencies on other contracts. During validation, the automatic checks write down their verdict (declared calls follow the direction of [C1](/principles/c-circulation), each format has one translator, each stream one producer, each trigger an absence alert). Publication makes the version and its schemas visible to every team that may need them.

Retirement erases nothing. The component stays listed with its status and its date, and its name is never handed to something else.

Skipping the proposal is not a shortcut. Without it, the component does not exist for the model, so it cannot be deployed and none of its accesses is granted ([F1](/principles/f-governance)).

## The states of a contract version

![The four states of a contract version, and who may use each](/img/diagrams/188-states-of-a-contract-version.drawio.png)

| State | Meaning | Who may use it | What moves it on |
|---|---|---|---|
| Proposed | Declared, under validation | No one in production; consumers may test against it | Automatic checks passed, and the design authority when needed |
| Published | The current version | Any consumer with an approved access | A newer major version is published |
| Deprecated | Still served beside the newer version, with an announced end | Existing consumers only; no new access is granted | Measured use reaches zero, or the announced date passes |
| Retired | No longer served | No one | Final; the version number is not reused |

Minor versions skip this sequence. Since no consumer can notice a compatible change, it replaces the published minor version in place (1.3 becomes 1.4 overnight). Only a major version opens a second line beside the first.

## Changes and their effect on consumers

![An upgrade of the system changes its connector and nothing else](/img/diagrams/189-an-internal-change-stops-at-the-adapter.drawio.png)

| Situation | Handling | Effect on consumers |
|---|---|---|
| A compatible addition, such as a new operation, a new event or an optional field | A minor version | None |
| An incompatible change, such as a field removed or renamed, or a changed meaning | A new major version, announced coexistence, the old one retired once its use has died out ([B3](/principles/b-contracts-and-data)) | They migrate at their own pace, within the announced period |
| An internal change of the system (an ERP upgrade) or of the format of a partner | Only the adapter concerned changes; the contract does not | None, as the contract tests prove |
| A new request from a consumer | A request to the owner, who accepts it, refuses it or points to an existing element | Depends on the decision |
| A new access to an existing contract | The access is declared and approved by the owner ([A4](/principles/a-separation-of-responsibilities)) | None for the other consumers |

## Classifying a change

![A change is compatible when no existing consumer can notice it](/img/diagrams/190-classifying-a-change.drawio.png)

Compatibility has one test, whether an existing consumer can notice the change. Most cases are mechanical, and the schema registry checks them each time a schema is published.

| Compatible | Breaking |
|---|---|
| Adding an optional field | Removing or renaming a field |
| Adding an operation or an event | Removing an operation or an event |
| Relaxing a constraint on input | Tightening a constraint on input |
| Adding a value to a list that consumers are told to accept unknown values from | Adding a value to a closed list that consumers check |
| Adding a field to an event | Changing the key of an event, which changes the order in which consumers read it |
| | Changing the meaning of a field, for example an amount from net to gross or a date from local time to UTC |

That last line slips past every automatic check, since the form stays identical. Until [Q9](/model/limits-and-open-questions) finds a better answer, treat a change of meaning as breaking, with a new major version.

## Two versions side by side

![Two major versions run side by side until the use of the old one is zero](/img/diagrams/191-two-versions-side-by-side.drawio.png)

Who pays for a breaking change? The producer, who knows it best. During the announced period it serves both major versions, and each consumer moves when its own calendar allows.

| Stage | What happens |
|---|---|
| Announcement | The new version is published with the date after which the old one may be retired, and every consumer of the old one is told |
| Coexistence | Both versions are served. For events, the producer publishes on both streams, or a translation publishes the old form from the new one |
| Measurement | Use is measured per version and per consumer, as calls per operation version and reads per stream version. The owner knows at any time who is still on the old version |
| Retirement | The old version is retired when its measured use is zero. Consumers outside the organization, whose use cannot always be measured, are given a date announced in advance |

Two major versions side by side are enough in practice. When a third appears, some retirement has stalled; the owner should find out why.

## Proof of non-regression

![Contract tests of consumers run at every change of the provider](/img/diagrams/192-proof-of-non-regression.drawio.png)

Each consumer writes down its expectations of a contract as contract tests, and the provider runs them at every change. Break one, and the change is incompatible by definition.

These tests take the consumer's point of view (what it sends, what it reads, which fields it relies on) but live with the provider, in its delivery pipeline. That is what lets a provider rewrite its inside entirely, or swap the system behind a connector, and still know before delivery whether anyone would notice.

One blind spot remains. An amount that moves from net to gross keeps its form, so no contract test fails; Q9 in [Limits, trade-offs and open questions](/model/limits-and-open-questions) discusses it.

## Accesses and triggers have a lifecycle too

Consumers request accesses; owners approve them; the catalog records them. An access goes away with the consumer or the version it uses, or after a defined period without traffic ([F4](/principles/f-governance)).

Triggers belong to their owner alone. The business owner moves the date of a close, the owner of an entry shifts the window of a partner, and every change is logged with its date. Months later, that log is what explains why a run never started.

## Retiring a component

![A component is retired in a fixed order](/img/diagrams/193-retiring-a-component.drawio.png)

A component is retired in a fixed order:

1. its triggers are stopped, so that nothing new starts;
2. the waits it holds are closed or moved to its successor;
3. its accesses to other components are removed, and the accesses others had to it;
4. its status becomes retired in the catalog, with the date and the reason.

Afterwards, the observed map should show no exchange involving it. Calls that still arrive reveal a consumer nobody ever declared.

## See also

- [B · Contracts and data](/principles/b-contracts-and-data)
- [F · Governance](/principles/f-governance)
- [Replacing the ERP](/case-studies/erp-replacement)
- [Governance roles, catalog and observability](/reference-implementation/governance-roles-and-catalog)
