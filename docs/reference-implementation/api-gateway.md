---
title: API Gateway for North-South Traffic
sidebar_position: 4
description: "The API gateway as the only door for north-south traffic, with authentication, quotas and versions, exposing entries and never connectors."
keywords: ["Apache Camel", "Apache Kafka", "Kubernetes", "service mesh", "API gateway", "GitOps"]
image: /img/previews/reference-implementation.png
---

Web shops, mobile applications and partners all come in through one door, the API gateway. It settles who consumes which API and in which version, and it enforces the limits. For the outside world, an API missing from the gateway does not exist.

![The API gateway exposes entries, never connectors](/img/diagrams/32-api-gateway.drawio.png)

## Concepts

*North-south traffic* enters or leaves the system; east-west traffic flows between internal services and is governed by the [service mesh](/reference-implementation/service-mesh). Toward the outside, the gateway acts as a *facade*, so services behind it can be split, merged or moved without any consumer noticing. It also carries *API lifecycle management*, where publication, versioning, deprecation and retirement each get an announcement and a date. And every API has a *contract*, an OpenAPI specification that is authoritative over any wiki page or code comment.

## What the gateway does

| Function | Purpose |
|---|---|
| Authentication and authorization of consumers | OAuth2, OpenID Connect or API keys, so that each consumer is identified before any call reaches the cluster |
| Quotas and rate limiting per consumer | A consumer that sends too much is slowed down at the door, before it loads an entry or a system |
| Versioning and routing | `/v1` and `/v2` of the same API are routed to the matching version of the entry |
| Developer portal and catalog | Consumers find the APIs, their specifications and the way to request access |

No business logic runs on the gateway, and no format is transformed there; both belong to entries ([A1](/principles/a-separation-of-responsibilities)).

Put simply, the gateway decides who may come in, and the entry decides what is valid once inside.

![What the gateway does to a request, and what it leaves to the entry](/img/diagrams/373-gateway-functions.drawio.png)

## Only entries are exposed

Only the APIs of entries get published. Sooner or later a partner asks to call "the ERP API" directly, and the answer stays no. [C1](/principles/c-circulation), applied at the border, says the outside reaches an entry, the entry a flow, and only the flow a connector.

| Exposed | Never exposed |
|---|---|
| The web entry that receives orders | The ERP connector that creates them |
| The partner entry that receives tracking updates | The WMS connector |
| A query entry that answers stock availability for partners | A flow, called directly |

What does that partner get instead? An entry that answers the stock question, with its own contract, quota and owner. Behind it, a flow either reads a local copy or calls the connector (the partner cannot tell which). The ERP's model never leaks out, and the partner's traffic never reaches the ERP unfiltered.

![A partner that needs stock gets an entry, never the connector](/img/diagrams/374-gateway-partner-stock.drawio.png)

## Rules

- Only entries are exposed on the gateway. A connector is never published outside.
- Every exposed API has an OpenAPI specification, an owner and a criticality class.
- A breaking change requires a new major version and an announced period during which both versions run ([B3](/principles/b-contracts-and-data)).
- The configuration of the gateway is declared in Git and deployed by GitOps. It is never changed by hand in production ([F1](/principles/f-governance)).

## Versions side by side

Suppose the web entry breaks its contract. Its new version is deployed beside the old one, with `/v1` routed to the old entry and `/v2` to the new. Both translate into the same published language and call the same flow, which therefore stays untouched. Since the gateway counts traffic per version, `/v1` can be retired once its traffic reaches zero; for consumers outside the organization whose use cannot be measured, retirement happens on the announced date instead.

![Two versions of an entry side by side, one flow behind](/img/diagrams/375-gateway-versions.drawio.png)

## Quotas protect what is behind

Gateway quotas are the first line of protection for everything behind. If a partner's integration loops and fires a thousand requests a second, the gateway slows it down, and the entry, the flow and the ERP connector keep seeing their usual load. Internal callers never pass through the gateway, though. That is why the connector keeps quotas of its own, per caller ([system connectors](/reference-implementation/camel-connectors)).

![Two quotas, at the gateway for the outside and the connector for the inside](/img/diagrams/376-gateway-quotas.drawio.png)

## Governance

- Exposing an API outside is decided by the team that owns the entry; the platform team carries out the configuration of the gateway; the design authority and security are consulted.
- Every exposed API appears in the catalog with its consumers, their quotas and the version they use.
- A consumer without traffic for a quarter is proposed for removal.

![Who decides and who configures when an API is exposed outside](/img/diagrams/377-gateway-governance.drawio.png)

## See also

- [Entries with Apache Camel](/reference-implementation/camel-entries)
- [Synchronous request through an entry](/patterns/request-through-an-entry)
- [Web order capture](/case-studies/web-order-capture)
