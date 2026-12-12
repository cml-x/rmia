---
title: "RMIA, the Reference Model for Integration Architecture"
sidebar_position: 1
slug: /
description: "RMIA is an open reference model for integration architecture: roles, 29 principles, patterns, case studies and a reference implementation, under CC BY 4.0."
keywords: ["integration architecture", "reference model", "enterprise integration", "integration principles", "integration patterns"]
image: /img/previews/home.png
---

RMIA, the Reference Model for Integration Architecture, is an open model. It defines how heterogeneous systems exchange data and trigger processing in a way that stays readable, can evolve, and can be governed. The model sets roles, directions of circulation and responsibilities, and prescribes no product.

![Yam carries a message through an entry, a business flow and a connector, to a system](/img/illustrations/crossing-the-roles.svg)

## The problem it treats

![Three roles and one transport](/img/diagrams/150-roles-and-transport.drawio.png)

Without rules, each new need creates a direct link between two systems. The number of links grows faster than the number of systems, proprietary formats spread, the core systems are called from everywhere, and no one can say who depends on what.

The model answers with three roles and one transport:

| Role | What it does | What it protects |
|---|---|---|
| **Entry** | Receives what an external emitter sends and translates it into the published language of a domain. It makes no business decision. | The rest of the estate, from an external format |
| **Business flow** | Carries the logic of a business process of a domain. It handles published languages only, never an external format. | The coherence of a process |
| **Connector** | Gives access to a coherent set of objects of a system, translates to and from its format, and publishes its changes. It makes no business decision. | A system |
| **Event bus** | Durable, asynchronous transport between those who publish and those who subscribe. | The availability of each domain from the others |

## Assumptions

The model is designed for a context where four conditions hold. Where one is missing, its cost may exceed its benefit: see [Limits, trade-offs and open questions](/model/limits-and-open-questions).

1. Several heterogeneous systems, some of which are core systems to protect.
2. Several teams that develop flows independently.
3. A long life: systems and partners will change during the life of the flows.
4. A need for traceability: who depends on what, and who has access to what.

## How the site is organized

![From the normative model to experience](/img/diagrams/151-how-the-site-is-organized.drawio.png)

| Section | Content | Status |
|---|---|---|
| [The model](/model) | Scope, vocabulary, roles, component boundaries, lifecycle, limits, conformance checklist | Normative |
| [Principles](/principles) | Twenty-nine principles in six families, each with an identifier, a level, a rationale, its usual violation and its verification | Normative |
| [Integration patterns](/patterns) | Generic patterns that combine the principles | Guidance |
| [Case studies](/case-studies) | The model applied to real situations, step by step | Examples |
| [Reference implementation](/reference-implementation) | One way to realize the model with Apache Camel, Apache Kafka and Kubernetes | Example, replaceable |
| [Field notes](/field-notes) | Lessons from applying the model | Experience |

## Normative terms

![What follows when a principle is not followed](/img/diagrams/152-normative-terms.drawio.png)

| Term | Meaning |
|---|---|
| **must** | Mandatory. An exception requires a written, dated derogation approved by the design authority. |
| **should** | Default behavior. Departing from it requires a justification documented in the catalog. |
| **may** | Left to the team. |

Each principle has a stable identifier (A1, C2) so that it can be cited, criticized and changed without ambiguity.

## An open model

RMIA is published under CC BY 4.0 and maintained in the open. A principle is revised when real cases show that respecting it costs more than it protects, or that it is regularly bypassed by derogation. To propose a change, a pattern, a case study or a field note, see [Contributing](/contributing).
