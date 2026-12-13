---
title: "Naming REST and HTTP APIs"
sidebar_label: "REST and HTTP APIs"
sidebar_position: 2
description: "API products, base paths, resources, operation ids, headers and API consumers named from the published language, while components keep the names of their roles."
keywords: ["naming conventions", "integration naming", "Kafka topic naming", "Apache Camel route naming", "integration catalog", "integration architecture"]
image: /img/previews/naming.png
---

HTTP is the most common way into an estate and the most common way out of a connector, which is why it produces the most badly named components. One team builds an HTTP front for the ERP and calls it `erp-api`; the next one builds `sap-rest-service`; a third exposes orders to partners as `rest-api`. The first two say how a system is reached, the third says nothing about who calls it.

In this ecosystem, `-api` is the marker of an entry, a component reached from outside over HTTP, named `<channel>-api` (`b2b-api`, `mobile-api`). That is the word REST developers expect, and the catalog declares it as the entry marker for HTTP ([N1](/naming/naming-rules#n1--the-name-states-the-role)). Flows and connectors that speak HTTP keep their own markers. A connector exposing a REST contract to the flows is still `cnx-…`, so that a name ending in `-api` always means a door to the outside. What the API adds is a second family of names, read by the people who call it: products, paths, resources, operation ids. Those come from the published language of the domain.

![An API takes the name of its contract; the component keeps the name of its role](/img/diagrams/506-naming-apis.drawio.png)

| Element | Pattern | Example |
|---|---|---|
| Entry exposing an API | `<channel>-api`, channel = audience | `b2b-api`, `mobile-api`, `web-api` |
| API product (gateway) | `<domain>-<resource>`, major version as product version | `sales-orders` v1 |
| Base path | `/<domain>/v<major>/<resource>` | `/sales/v1/orders` |
| Process action | `/<resource>/{id}:<verb>` | `/sales/v1/orders/{id}:cancel` |
| OpenAPI `operationId` | `<object>.<action>` of the published language | `order.create`, `order.cancel` |
| Connector service | the component name | `cnx-orion-sales` |
| Connector path | `/v<major>/<resource>` | `/v1/customers/{id}` for `customer.read` |
| API consumer (application, key) | partner code or component name | `distributor`, `mobile-api` |

## Entries that expose an API

The marker says HTTP; the channel says who calls. The web shop calls `web-api`, the mobile application calls `mobile-api`, and a distributor that stops sending files calls `b2b-api`. A single `rest-api` or `partner-api` for every caller would put audiences with different security models, quotas and contracts behind one name.

A partner API with its own authentication, its own quotas and its own onboarding is the `b2b` channel, and its entry is `b2b-api`. For a public API open to anyone with a key, the entry is `public-api`. An organization that has chosen another word for HTTP entries in its catalog (`-gw`, `-rest`) applies it the same way; the rule is that the list is closed, not that the word is `-api`. When the same audience is reached through two transports (EDI files and an HTTP API for the same distributors), the entries stay separate, because each translates a different external format ([A2](/principles/a-separation-of-responsibilities)). They are `edi-gateway` and `b2b-api`, or `b2b-gateway` and `b2b-api` when the catalog codes the partner channel once.

![The channel of an entry names its audience; HTTP is only the transport](/img/diagrams/510-rest-entries-by-audience.drawio.png)

## Products, paths and resources

On the gateway, an API product groups the operations offered to one audience on one subject. It is named after the published language, `<domain>-<resource>`, as in `sales-orders` or `logistics-shipments`. The product version is the major version of its contract. Minor versions stay invisible.

Paths repeat that structure. `/sales/v1/orders` reads as the domain, the major version and the resource; `/sales/v1/orders/{id}` is one order. Resources are plural nouns of the published language (`orders`, `customers`, `shipments`), in lowercase, with hyphens when a noun has two words (`price-lists`).

The ERP's own vocabulary (`VBAK`, `sales-documents`) stays behind the connector ([A1](/principles/a-separation-of-responsibilities)).

Standard verbs carry most actions, where `POST` creates, `GET` reads and `PATCH` changes. A process verb that is more than a change of fields, such as cancelling an order or releasing a blocked one, gets its own action path, `/sales/v1/orders/{id}:cancel` or `/sales/v1/orders/{id}:release`, with the verb taken from the list kept with the published language. Written as `PATCH {"status": "cancelled"}`, a cancellation hides a business decision in a field update, and the flow can no longer tell a correction from a cancellation.

Why the version in the path and in the product, and never in a component name? Because a v2 contract is served by the same `b2b-api` for as long as v1 lives beside it ([B3](/principles/b-contracts-and-data)). Naming the component `b2b-api-v2` would mean deploying a second entry, with its own translation, for a change of contract.

![A path reads as domain, major version, resource, identifier and process verb](/img/diagrams/511-rest-path-anatomy.drawio.png)

## Operation ids and routes

The OpenAPI `operationId` of each operation is the object and action of the published language, for example `order.create`, `order.cancel` or `customer.read`. It is what generated clients show to developers, and it is the bridge to the routes that serve the operation.

Each component in the chain then names its route with its own role and scope in front of the same object ([N7](/naming/naming-rules#n7--one-name-per-element-everywhere)). Suppose a partner calls `order.create` on `sales-orders` v1; `b2b-api` receives it in `api.b2b.order.receive`; `sales-flow` runs `flow.sales.order.create`; the flow calls `cnx-orion-sales`, which runs `cnx.orion.order.create`. Filtered on one correlation identifier, the logs show `order` in every route of the chain, and the first two segments of each route say which component wrote the line.

| Where | Name |
|---|---|
| OpenAPI `operationId` on the product | `order.create` |
| Route of the entry | `api.b2b.order.receive` |
| Route of the flow | `flow.sales.order.create` |
| Operation of the connector | `order.create` on `cnx-orion-sales` |
| Route of the connector | `cnx.orion.order.create` |

The entry's verb is `receive`, because an entry translates and hands over without deciding ([A1](/principles/a-separation-of-responsibilities)); the decision to create is the flow's.

![One operation id, and the route that serves it in each component](/img/diagrams/512-rest-operation-routes.drawio.png)

## Connector contracts over HTTP

A connector reached synchronously by flows exposes its contract as an internal HTTP API through the mesh. The service carries the component name (`cnx-orion-sales`), so the address a flow calls, the name in a trace and the owner in the catalog are one string. Inside, paths name the resources of the connector's operations, so `GET /v1/customers/{id}` is `customer.read` and `POST /v1/orders` is `order.create`. The internal contract has no domain segment in its path, because the connector serves one system's objects and its name already says which. It is never published on the external gateway either, since partners reach the estate through an entry ([A3](/principles/a-separation-of-responsibilities), [C1](/principles/c-circulation)).

Hosted services that push notifications to the estate (webhooks of a CRM, a payment provider or a carrier platform) are received by the connector of that system, under a path of its contract such as `/v1/notifications/payments`. A webhook sent by a partner or an emitter of the estate's own channels, on the other hand, reaches an entry.

![A flow calls the connector by its component name; each path is one operation](/img/diagrams/513-rest-connector-contract.drawio.png)

## Headers and API consumers

Headers that every component reads are named once for the whole estate, in the common foundation. Two are needed by every chain: the correlation identifier, created at the entry and propagated to the connector ([F3](/principles/f-governance)), and `Idempotency-Key` on writes ([E1](/principles/e-reliability)). The W3C `traceparent` header carries tracing. Choose the correlation header's name once (for example `X-Correlation-Id`) and never let a team introduce a synonym, because a second name breaks the chain at the first component that reads only one of them. Each caller registered on the gateway (an application, a key, an OAuth client) is named after who calls. A partner takes its partner code (`distributor`), an internal component its component name. Quotas, revocations and audit lines then name a caller that the catalog can resolve to an owner ([N6](/naming/naming-rules#n6--a-name-leads-to-its-owner)). Nobody can revoke a key called `key-prod-3` with confidence during an incident.

![Callers registered on the gateway are named after the partner or the component that calls](/img/diagrams/514-rest-consumers.drawio.png)

## Regions and subsidiaries

A group with regional gateways (EMEA, APAC, Americas) keeps one product name and one set of paths everywhere, and `sales-orders` v1 answers `/sales/v1/orders` on each regional gateway. The region lives in the host name chosen by the platform and in the gateway's configuration, never in the path ([N2](/naming/naming-rules#n2--the-scope-is-a-domain-a-system-or-a-channel)). Clients are written once. When a partner moves from one region to another, it changes a host and keeps its client.

A subsidiary qualifier enters an API name only when the contract itself differs for that subsidiary. If the French subsidiary runs its own ERP and its own order process, its partners reach a product that serves that process, and the domain code carries the qualifier as elsewhere, giving `sales-fr-orders` and `/sales-fr/v1/orders`. Where a company code only selects data inside one shared process, it stays a field of the contract.

| Situation | Product and path | Where the region or entity is |
|---|---|---|
| One contract, regional gateways | `sales-orders`, `/sales/v1/orders` | Host and gateway configuration |
| One global ERP, several companies | `sales-orders`, `/sales/v1/orders` | `companyCode` field of the order |
| A subsidiary with its own process | `sales-fr-orders`, `/sales-fr/v1/orders` | Domain code |
| A country regulation with its own contract | `billing-einvoicing-fr`, `/billing-einvoicing-fr/v1/invoices` | Domain code, as for the flow |

![One product on every regional gateway; a qualifier only when the contract differs](/img/diagrams/515-rest-regional-gateways.drawio.png)

## Names that point to a problem

| Name seen | What it usually means | What to do |
|---|---|---|
| `rest-api`, `api-entry` | The transport named, the audience missing | Name the channel, as in `b2b-api`, `mobile-api` |
| `cnx-orion-api`, `orders-api` for a connector or a flow | `-api` used outside the entries, so it no longer means "reached from outside" | `cnx-orion-sales`, `sales-flow` |
| `erp-api`, `sap-rest-service` | A connector named after its technique, or an HTTP front over the ERP that bypasses the connector | Name it `cnx-orion-<object set>`, or merge it into the existing connector ([A3](/principles/a-separation-of-responsibilities)) |
| `/api/v2/getOrderData` | Verb in the path, version without a domain, system vocabulary | `GET /sales/v2/orders/{id}` |
| `orders-service-v2` | A version in a component name | One component, two contract versions in the paths |
| `/vbak/{vbeln}` | ERP tables and fields exposed to callers | Resources of the published language behind the connector |
| `key-prod-3`, `test-app` | Callers nobody can trace | Partner code or component name |

## See also

- [Naming entries, business flows and connectors](/naming/entries-flows-and-connectors)
- [API gateway](/reference-implementation/api-gateway)
- [Request through an entry](/patterns/request-through-an-entry)
- [Naming rules for integration components](/naming/naming-rules)
