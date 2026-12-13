---
title: System Connectors With Apache Camel
sidebar_position: 7
description: "System connectors with Apache Camel, covering business operations, change capture, translation, protection of the system and what a connector never does."
keywords: ["Apache Camel", "Apache Kafka", "Kubernetes", "service mesh", "API gateway", "GitOps"]
image: /img/previews/reference-implementation.png
---

A connector is the only component allowed to talk to a system such as the ERP, the CRM or the WMS. It isolates the technical complexity of that system (its protocol, its authentication, its proprietary format) from everything else. When the ERP changes, only its connector changes.

![Inside a system connector](/img/diagrams/35-camel-connectors.drawio.png)

## Concepts

- **Adapter**, in the sense of hexagonal architecture. It translates between the language of a system and the published language of a domain.
- **Anti-corruption layer.** It keeps the concepts of the ERP from spreading into the rest of the estate.
- **Single access point.** Every rule of access to the system (quotas, retries, cache, credentials) is concentrated in one place ([A3](/principles/a-separation-of-responsibilities)).
- **Circuit breaker.** It stops calls when the system is in difficulty, so as not to make things worse.

## What a connector does

| Responsibility | How |
|---|---|
| Expose simple business operations, synchronously | Internal REST operations such as `read customer` and `create order`, each described by an OpenAPI specification |
| Publish the changes of the system | Change capture or polling with a resume point, published on Kafka (`erp.customer.changed`) |
| Translate | Between the format of the system and the published language |
| Protect the system | Quota per caller, cache with a declared lifetime, one level of retries, circuit breaker |
| Hold the credentials | The only holder of the technical account of the system, stored in a vault such as Vault |

## What a connector never does

- Carry a business rule or a routing decided by the business. "Which price applies today" and "which warehouse ships this order" are decisions; they belong to a flow ([A1](/principles/a-separation-of-responsibilities)).
- Call another connector or a business flow. A connector is the end of a synchronous chain ([C1](/principles/c-circulation)).
- Republish a change it wrote itself into its system ([C5](/principles/c-circulation)).

![What a connector never does](/img/diagrams/392-connector-never.drawio.png)

## Protection, in detail

| Concern | Mechanism in the connector |
|---|---|
| Quota per caller | Rate limiting per calling identity, so the sales flow and the catalog flow each have their own limit |
| Duplicate writes | With the `Idempotency-Key` header and the Camel idempotent consumer, a write repeated with the same key returns the first result |
| Data that changes rarely | A cache with a declared lifetime; stock and prices are read live |
| A slow system | A circuit breaker opens after repeated failures and answers immediately with an error, until the system recovers |
| Transient failures | One level of retries, here or in the mesh, never both ([E4](/principles/e-reliability)) |

A write is never retried without an idempotency key. A synchronous read of reference data that repeats for every order is a sign that the data should circulate as events instead ([C2](/principles/c-circulation)).

![What a call crosses inside the connector before it reaches the ERP](/img/diagrams/391-connector-protection.drawio.png)

## Rules

- One connector is one application, deployed in its own namespace, such as `system-erp`.
- It is the only holder of the secrets of the system. A policy refuses an ERP secret outside the namespace of its connector.
- Routes are named `cnx.<system>.<object>.<action>`, for example `cnx.erp.customer.read`.
- The owner is the team that knows the system, or the integration team.

## One system, several connectors

A large system can have several connectors, one per object or per domain, for example `cnx-erp-sales` and `cnx-erp-finance`. Each object is reached through one connector only. Splitting helps when the operations of a system belong to teams with different paces, or when the volumes are very different. Finance closing at night and sales capturing orders all day do not need to share a deployment.

![One system, several connectors, one connector per object](/img/diagrams/393-connector-several-per-system.drawio.png)

## Testing a connector

- Contract tests, written from the expectations of each consumer, run against each new version of the connector ([B1](/principles/b-contracts-and-data)).
- A simulator of the system replaces the real one in the pipeline and answers the operations the connector uses, including errors and slow answers.
- A failure test checks that the circuit breaker opens, that retries stop at their limit, and that the error reaches the caller with a code it can handle.

![Testing a connector without the real system](/img/diagrams/394-connector-tests.drawio.png)

## See also

- [A · Separation of responsibilities](/principles/a-separation-of-responsibilities)
- [Single access point to a core system](/patterns/single-access-to-a-core-system)
- [Change capture at the connector](/patterns/change-capture-at-the-connector)
- [Replacing the ERP](/case-studies/erp-replacement)
