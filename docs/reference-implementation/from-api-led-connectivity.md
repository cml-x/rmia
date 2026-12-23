---
title: "From API-Led Connectivity to the Roles of RMIA"
sidebar_position: 13
description: "Experience, process and system APIs mapped to the entries, business flows and connectors of RMIA, with the points where the correspondence stops."
keywords: ["Apache Camel", "Apache Kafka", "Kubernetes", "service mesh", "API gateway", "GitOps"]
image: /img/previews/reference-implementation.png
---

API-led connectivity divides an estate into experience, process and system APIs. The model shares three things with it, as [scope and assumptions](/model/scope-and-assumptions) states: three layers, a single access per system, and the reuse of that access. This page is for teams whose estate already follows those layers, for example on MuleSoft. It places each layer beside the role that takes over from it, then lists where the correspondence stops.

## Each layer and its role

| API-led layer | Role in the model | What stays the same | What the model asks for |
|---|---|---|---|
| Experience API | [Entry](/model/component-boundaries#entries) | One component faces a channel and adapts the exchange to it | The emitter may also be a partner or a file. The entry translates into the published language of a domain and makes no business decision ([A1](/principles/a-separation-of-responsibilities)) |
| Process API | [Business flow](/model/component-boundaries#business-flows) | The logic of a process is kept apart from channels and systems | The flow belongs to one domain and handles published languages only. It carries the compensations and the waits of the process ([E4, E5](/principles/e-reliability)) |
| System API | [Connector](/model/component-boundaries#connectors) | Access to a system goes through one place ([A3](/principles/a-separation-of-responsibilities)) | The connector also publishes the changes of its system, and owns that trigger ([D1](/principles/d-triggering)) |

The event bus is absent from the table because it is a transport and holds no role. In the model it carries reference data and the exchanges between domains ([C2](/principles/c-circulation)).

## Where the correspondence stops

An API that changes name does not conform for that reason alone. The situations below call for a change of design.

| Situation in the existing estate | What the model asks for | Principle |
|---|---|---|
| An experience API calls a system API directly | An entry never calls a connector. The request goes through a business flow | [C1](/principles/c-circulation), must |
| A process API calls another process API | A flow never calls another flow synchronously. Shared logic becomes a library, or an event triggers the other flow | [C1](/principles/c-circulation), must |
| A system API was built for one consumer | A connector is divided by system, or by domain of a large system, and each object belongs to one connector | [A3](/principles/a-separation-of-responsibilities), must |
| One data model serves the whole enterprise | Each domain has its published language | [B2](/principles/b-contracts-and-data), should |
| Reference data is read by a request at each use | The connector publishes complete events and each consumer keeps a local copy | [C2, C3](/principles/c-circulation), should |
| A schedule or a file transfer has no declared owner | Each trigger belongs to a role, and it is declared outside the code | [D1, D2](/principles/d-triggering), must |

## Reviewing an existing chain

The [conformance checklist](/model/conformance-checklist) serves as a review grid before production, and its seventeen questions can be put to a chain that is about to be migrated. Questions 1, 2, 5, 7, 8 and 11 bear on the points of this page.

An estate does not have to conform all at once. Links that predate the model are declared, given an owner and recorded as derogations with a review date ([F1, F6](/principles/f-governance)).

## The level below the architecture

This page stays at the level of roles. For an estate built on MuleSoft, the [migration guide of RMIA Platform](https://www.rmia.io/from-mulesoft) gives the correspondence of the building blocks, from Mule flows and DataWeave scripts to API policies and environments, and the order in which to migrate them.

MuleSoft and DataWeave are trademarks of their owner, with which RMIA has no affiliation.

## See also

- [Component boundaries per role](/model/component-boundaries)
- [Conformance checklist of an integration chain](/model/conformance-checklist)
- [Scope, assumptions and normative terms](/model/scope-and-assumptions)
