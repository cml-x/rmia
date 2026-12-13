---
title: Principle-to-Mechanism Mapping Table
sidebar_position: 2
description: "Each of the 29 RMIA principles mapped to the mechanism that realizes it with Apache Camel, Kafka, Kubernetes, a service mesh and an API gateway."
keywords: ["Apache Camel", "Apache Kafka", "Kubernetes", "service mesh", "API gateway", "GitOps"]
image: /img/previews/reference-implementation.png
---

This page opens the reference implementation. It shows one way to realize the model, with Apache Camel for entries, flows and connectors, Apache Kafka for the event bus, Kubernetes for execution, a service mesh for east-west traffic and an API gateway for north-south traffic. None of these products is required by the model. They give its rules a mechanism, and each can be replaced by another product that provides the same mechanism.

[F5](/principles/f-governance) asks every implementation for a mapping table that gives, for each principle, the mechanism that realizes it and the way it is checked. This is the table of the reference implementation. An organization that builds on other products writes its own table with the same rows.

![Where each mechanism sits in the reference implementation](/img/diagrams/30-reference-implementation-map.drawio.png)

## How to read the table

Each row gives a principle, the mechanism that realizes it here, and how conformance is checked. Three kinds of check appear:

| Check | Meaning |
|---|---|
| Automatic | A policy, a test or a platform setting refuses what breaks the principle, without anyone having to look |
| Review | A person checks it, usually the owner of the component or the design authority, when the change is proposed |
| Observed | Conformance is measured after deployment, from traces, logs or reconciliations |

A principle can combine several checks. [F2](/principles/f-governance) asks that as many rows as possible be automatic; the rows that are not show where the implementation still depends on discipline.

## A · Separation of responsibilities

| Principle | Mechanism | Check |
|---|---|---|
| [A1](/principles/a-separation-of-responsibilities) Separate translation from decision | Entries and connectors map external formats to the published language; flows only handle published-language schemas from the registry | Review of the dependencies of each flow; no external schema in a flow project |
| [A2](/principles/a-separation-of-responsibilities) One point of translation per format | One entry per channel, with a profile per emitter; read access to a drop folder or partner endpoint granted to that entry only | Automatic, as the credentials of the partner are readable in one namespace only |
| [A3](/principles/a-separation-of-responsibilities) One access point per object | The five locks toward the ERP (closed outgoing traffic, invisible destination, named egress, protected locks, a single account on the ERP side) | Automatic, by a scheduled test that calls the ERP from another namespace and passes only if the call fails |
| [A4](/principles/a-separation-of-responsibilities) Explicit ownership | Mandatory `owner` label on every deployment and topic; access policies live in the repository of the owner | Automatic, by a policy that refuses a deployment without the label |

![Mechanism and check per principle of family A](/img/diagrams/360-mapping-family-a.drawio.png)

## B · Contracts and data

| Principle | Mechanism | Check |
|---|---|---|
| [B1](/principles/b-contracts-and-data) Depend on contracts | OpenAPI specifications for connector operations, schemas in the registry for events; no shared storage between applications | Automatic, through contract tests in the pipeline of the producer |
| [B2](/principles/b-contracts-and-data) One published language per domain | Schemas grouped by domain in the registry, each with an owning domain | Review by the design authority when a new schema is published |
| [B3](/principles/b-contracts-and-data) Compatible evolution | Backward compatibility enforced by the registry; a breaking change creates a new versioned topic or API version | Automatic, since the registry refuses an incompatible schema; use per version measured |
| [B4](/principles/b-contracts-and-data) One source of truth | One producer per topic, with write rights granted to that producer only | Automatic through topic access rights, and observed through the reconciliation of critical copies |

![Mechanism and check per principle of family B](/img/diagrams/361-mapping-family-b.drawio.png)

## C · Circulation

| Principle | Mechanism | Check |
|---|---|---|
| [C1](/principles/c-circulation) One direction for synchronous calls | Authorization policies of the mesh allow entry → flow → connector only | Automatic with deny by default, and observed on the call graph of the mesh |
| [C2](/principles/c-circulation) Asynchronous by default | Reference data on Kafka topics; local copies in flows | Review, where each synchronous dependency carries its justification; observed, with repeated reads reported |
| [C3](/principles/c-circulation) Complete facts | Event-carried state transfer, schemas reviewed at publication | Review |
| [C4](/principles/c-circulation) Large volumes by reference | Object storage for documents; events carry a reference and a fingerprint | Automatic, by the maximum message size on the broker |
| [C5](/principles/c-circulation) No event loop | Connectors skip changes they wrote themselves; chain identifier in Kafka headers | Observed, with an alert when the same chain identifier is repeated on one object |

![Mechanism and check per principle of family C](/img/diagrams/362-mapping-family-c.drawio.png)

## D · Triggering

| Principle | Mechanism | Check |
|---|---|---|
| [D1](/principles/d-triggering) Trigger owned by the right role | Each trigger type is implemented in the role that owns it ([trigger typology](/reference-implementation/trigger-typology)) | Review, helped by the `trigger` label |
| [D2](/principles/d-triggering) Every trigger declared | Schedules are parameters in Git, with expression and time zone | Automatic, as a policy refuses a scheduled or file trigger without its label and absence window |
| [D3](/principles/d-triggering) Absence is an event | An absence alert per trigger, routed to the business owner | Automatic, with no declared trigger left without its alert |
| [D4](/principles/d-triggering) One execution per trigger | Camel master component, leader lease, consumer groups, jobs that forbid concurrent runs | Test of scheduled and file triggers with several instances |

![Mechanism and check per principle of family D](/img/diagrams/363-mapping-family-d.drawio.png)

## E · Reliability

| Principle | Mechanism | Check |
|---|---|---|
| [E1](/principles/e-reliability) Replayable processing | `Idempotency-Key` header and idempotent consumer on writes; business keys on events | Test by a full replay before production |
| [E2](/principles/e-reliability) Partial failure tolerated | Splitter with per-item error handling; a report event per batch | Review of the flow design |
| [E3](/principles/e-reliability) No silent loss | The Camel starter routes failures to the error queue of the domain and raises an alert | Automatic, inherited from the starter, and a test that a failure reaches the queue |
| [E4](/principles/e-reliability) Errors handled by the right role | Retries in the connector only; compensation in the flow; rejection at the entry | Review that retry settings exist in connectors only |
| [E5](/principles/e-reliability) Waits with an owner and a deadline | Persisted waits in the flow, with an expiry action | Observed in the inventory of waits with their age |
| [E6](/principles/e-reliability) Consistency checked | Scheduled reconciliations of critical copies against the master | Observed, as gaps above a threshold raise an alert |

![Mechanism and check per principle of family E](/img/diagrams/364-mapping-family-e.drawio.png)

## F · Governance

| Principle | Mechanism | Check |
|---|---|---|
| [F1](/principles/f-governance) Declared or nonexistent | GitOps, where only what is in Git is deployed; catalog generated from Git and labels | Automatic, the cluster being aligned on Git continuously |
| [F2](/principles/f-governance) Executable rules | Kyverno or OPA policies at each deployment | Automatic |
| [F3](/principles/f-governance) End-to-end traceability | Correlation identifier created at the entry, propagated in HTTP and Kafka headers; OpenTelemetry traces | Automatic, inherited from the starter |
| [F4](/principles/f-governance) Declared map against reality | Call graph of the mesh and traces compared with the catalog | Observed in a periodic report of gaps |
| [F5](/principles/f-governance) Technology neutrality | This table | Review when a product changes |
| [F6](/principles/f-governance) Explicit derogation | A register of derogations in Git, with review dates | Review at each review date |

![Mechanism and check per principle of family F](/img/diagrams/365-mapping-family-f.drawio.png)

## What the table does not cover

Some rows rely on review, and no tool replaces the judgment they ask for, on whether a rule is a business rule ([A1](/principles/a-separation-of-responsibilities)), whether an event is complete enough ([C3](/principles/c-circulation)), or whether a new schema means what its fields say ([B2](/principles/b-contracts-and-data)). The implementation makes these reviews short by giving the reviewer the right inputs, namely the dependencies of a flow, the schema and its owner, and the catalog entry of the chain.

Changes of meaning without a change of form escape every row of the table. [Q9](/model/limits-and-open-questions) records the problem.

## See also

- [F · Governance](/principles/f-governance), F5
- [Conformance checklist of an integration chain](/model/conformance-checklist)
- [Kubernetes, GitOps and policies as code](/reference-implementation/kubernetes-gitops-and-policies)
