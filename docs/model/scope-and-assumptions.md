---
title: Scope, Assumptions and Normative Terms
sidebar_position: 2
description: "What the RMIA integration model covers, the organizations it assumes, and the meaning of the normative terms must, should and may."
keywords: ["integration architecture", "layered integration model", "entries", "business flows", "connectors", "event bus"]
image: /img/previews/model.png
---

The model defines how heterogeneous systems exchange data and trigger processing in a way that stays readable, can evolve and can be governed. It sets roles, directions of circulation and responsibilities, and prescribes no product.

This part of RMIA is normative. It fixes the vocabulary, the principles and the conformance criteria every implementation is measured against, and it states its own limits so that they can be discussed. This page says what the model covers and what it assumes about the organization that applies it. It also explains how its normative terms are read.

![What the model covers, and what it leaves to others](/img/diagrams/153-scope-map.drawio.png)

## The problem treated

![Direct links grow faster than systems](/img/diagrams/154-growth-of-direct-links.drawio.png)

![On the left, six systems tied by a tangle of point-to-point links; on the right, one route that Yam walks between them](/img/illustrations/many-links-to-one-route.svg)

Without rules, each new need creates a direct link between two systems. The number of links grows faster than the number of systems, proprietary formats spread, core systems are called from everywhere, and no one can say any longer who depends on what.

The growth is easy to count. Between ten systems, the possible point-to-point links number forty-five; between thirty, they number four hundred and thirty-five. Not every pair is linked in practice, but every link that exists carries its own format, schedule, error handling and access, all of which someone must know about. When a system is replaced, each link to it is rewritten. When a partner changes its format, each component that reads that format changes too.

The model answers with three decisions, each developed in its principles:

- formats are translated once, at the border, and the inside of the estate speaks published languages ([A](/principles/a-separation-of-responsibilities), [B](/principles/b-contracts-and-data));
- calls follow one direction and everything that can wait goes through events ([C](/principles/c-circulation));
- every trigger, wait, component, contract and access is declared, owned and checked ([D](/principles/d-triggering), [E](/principles/e-reliability), [F](/principles/f-governance)).

## Scope

![At the border of the scope stand an emitter on one side and a subscriber on the other](/img/diagrams/155-cases-at-the-border-of-the-scope.drawio.png)

| In scope | Out of scope |
|---|---|
| Integration between the applications of the enterprise (A2A) | Bulk loading of analytical warehouses, which belongs to data pipelines |
| Integration with external partners (B2B) | Integration inside a single application |
| Every way of triggering a processing, whether request, file, schedule, event or data change | User interfaces |

The boundaries call for a few clarifications.

| Case | Position of the model |
|---|---|
| Analytical pipelines | A pipeline that copies whole tables every night into a warehouse follows other rules, with volume first, transformations in bulk and no business decision on each record. When an analytical platform consumes the events of the estate, it is a subscriber like any other, and the model applies to the access it requests |
| Modules of one application | Two modules deployed and released together are not integrated in the sense of the model. Once they are released separately and owned by different teams, they are two systems |
| User interfaces | A screen that calls a system is not an integration. A web shop or a mobile application that sends orders to the estate is an emitter, and it reaches the estate through an entry |
| Services exposed to partners | When the organization exposes its own services to partners, those partners are emitters, and the services they call are entries |

## Assumptions

![Each assumption justifies a part of the model](/img/diagrams/156-assumptions-and-what-they-justify.drawio.png)

The model is designed for a context where the four conditions below hold. Where one is missing, the model may cost more than it brings (see [Limits, trade-offs and open questions](/model/limits-and-open-questions), Q8).

1. Several heterogeneous systems, some of which are core systems to protect.
2. Several teams that develop flows independently.
3. A long life, in which systems and partners will change while the flows are in use.
4. A need for traceability, that is, knowing who depends on what, and who has access to what.

Each assumption justifies a part of the model. With no core system to protect, the single access point of [A3](/principles/a-separation-of-responsibilities) protects little. A single team gains little from ownership ([A4](/principles/a-separation-of-responsibilities)) and contracts ([B1](/principles/b-contracts-and-data)), since its members already talk to each other. If systems and partners never change, the cost of the double translation is never paid back. And where no one needs to know who depends on what, the catalog ([F1](/principles/f-governance)) is paperwork.

An organization that meets two of the four conditions can still use the model. It should start with the principles that protect what it has, and keep the others for when it grows.

## What the model is not

![A chain conforms or it does not, principle by principle](/img/diagrams/157-conforms-or-not.drawio.png)

The model is neither a product, nor a network topology, nor a project method. Any implementation, the [reference implementation](/reference-implementation) included, must be able to show how it satisfies each principle.

It is not a maturity scale either. A chain conforms or it does not, principle by principle, and a derogation says so in writing. There is no level three of integration.

## How the model relates to other approaches

![What the model borrows, and what it adds](/img/diagrams/158-relation-to-other-approaches.drawio.png)

The model borrows from approaches that architects already know, and its position toward each is stated here so that readers can place it.

| Approach | What the model shares with it | Where the model differs |
|---|---|---|
| Central integration bus (ESB) | A single place to translate formats, mediation between systems | Translation sits at the border in adapters owned by the teams that know each format or system. The bus carries events and holds no logic |
| API-led connectivity (system, process and experience APIs) | Three layers, a single access per system, reuse of system access | Entries face emitters, including files and partners; asynchronous events are the default between domains; triggers other than requests are first-class. See [the layers mapped to the roles](/reference-implementation/from-api-led-connectivity) |
| Event-driven architecture | Events as the default for reference data and between domains, complete facts, subscribers unknown to the publisher | Synchronous calls keep a place, constrained in direction. Every event stream has one producer and an owner |
| Domain-driven design | Domains, published languages, translation between domains | The model applies these ideas to integration components and adds rules for triggers, waits, batches and governance |
| Data mesh | Domain ownership, data treated as a product with a contract | The model concerns operational exchanges between systems; analytical data products are out of scope |

None of these approaches is wrong. The model combines parts of them and adds what integration estates usually lack. That is an owner for every trigger and rules for batches and waits, under a governance that machines can check.

## Normative terms

![What follows when a principle is not followed](/img/diagrams/152-normative-terms.drawio.png)

| Term | Meaning |
|---|---|
| **must** | Mandatory. An exception requires a written, dated derogation approved by the design authority ([F6](/principles/f-governance)). |
| **should** | Default behavior. Departing from it requires a justification documented in the catalog. |
| **may** | Left to the judgment of the team. |

Each principle carries a stable identifier (A1, C2) so that it can be cited, criticized and changed without ambiguity. An identifier is never reused.

The levels have consequences in a review. A departure from a **must** principle without a derogation is a nonconformity, whatever its reason. A departure from a **should** principle is a choice the team explains in its design; the reviewer checks that the explanation exists and holds. Of the twenty-nine principles, twenty-three are at the level **must** and six at the level **should**: B2, C2, C3, E6, F2 and F4.

## What conformance means

![An estate does not have to conform all at once](/img/diagrams/159-an-estate-conforms-over-time.drawio.png)

Conformance is assessed chain by chain, and component by component. A chain conforms when each question of the [conformance checklist](/model/conformance-checklist) can be answered yes, or when the matching derogation can be shown. An implementation conforms when its [mapping table](/reference-implementation/principle-to-mechanism-mapping) gives a mechanism for every **must** principle ([F5](/principles/f-governance)).

An estate does not have to conform all at once. Historical links that predate the model are declared, given an owner and recorded as derogations ([F1](/principles/f-governance), [F6](/principles/f-governance)). The register then shows how far the estate is from the model, and each review date is a chance to close the gap.

## See also

- [Vocabulary of the model](/model/vocabulary)
- [Layered overview of the model](/model/layered-overview)
- [Conformance checklist of an integration chain](/model/conformance-checklist)
- [Limits, trade-offs and open questions](/model/limits-and-open-questions)
