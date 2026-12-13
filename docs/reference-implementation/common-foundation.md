---
title: Common Foundation and Repository Layout
sidebar_position: 10
description: "The Camel starter, Kamelets and published-language schemas every integration inherits, with the repository layout and naming conventions."
keywords: ["Apache Camel", "Apache Kafka", "Kubernetes", "service mesh", "API gateway", "GitOps"]
image: /img/previews/reference-implementation.png
---

Standards that depend on discipline erode within a year. This foundation puts them in what a new project copies on its first day (the starter, the Kamelets, the schemas in the registry), so a team gets error queues, correlation and traces before it writes a route. Building a component the easy way and building it the conforming way end up being the same thing.

![The common foundation every application inherits](/img/diagrams/38-common-foundation.drawio.png)

## What the foundation contains

| Element | Role | Content |
|---|---|---|
| Camel starter | The project template every application inherits | Error handling and error queue, correlation identifier, OpenTelemetry traces, metrics, logs without personal data, reading of secrets |
| Kamelets | Reusable technical building blocks | Read an SFTP server, call an OAuth2 API, publish to Kafka with a schema |
| Published-language schemas | Contracts shared between layers | Avro or JSON Schema definitions of Customer, Item, Order, published in the registry |

## Concepts

Three ideas sit underneath. With a canonical format per domain, each system's format is translated once, into the published language, instead of into every other system's format ([B2](/principles/b-contracts-and-data)). Teams share contracts, in the form of schemas, and avoid a large shared library, whose every release would tie their delivery cycles together ([B1](/principles/b-contracts-and-data)). And the golden path means that whatever the standard way of doing something is, it should also be the shortest one.

## The starter

No application begins from an empty project. Generated from the starter, it inherits behaviors that several principles require:

| Behavior | Principle |
|---|---|
| A message that fails after retries goes to the error queue of the domain, with an alert | [E3](/principles/e-reliability) |
| The correlation identifier is read from incoming headers, created if absent, written to outgoing headers and logs | [F3](/principles/f-governance) |
| Traces and metrics are exported without code in the routes | [F4](/principles/f-governance) |
| Logs mask personal data | Security |
| Secrets are read from the vault, never from configuration files | [A3](/principles/a-separation-of-responsibilities) |

Nobody has to remember these rules. Breaking one takes deliberate work (removing a dependency, overriding the error handler), and the platform's policies refuse most such attempts at deployment.

![What an application inherits from the starter without writing it](/img/diagrams/405-foundation-starter.drawio.png)

## Kamelets

A Kamelet is a building block configured in a route, with no code of its own. Reading a partner's SFTP server, for instance, takes four parameters (host, folder, credentials, marker file), so the next partner on the same protocol is one more configuration. Ownership sits with the platform team, which tests and versions every Kamelet. What if one does not quite fit? Teams ask for a change. A private copy would drift from the tested version at the first fix.

![One Kamelet, a configuration per partner](/img/diagrams/406-foundation-kamelet.drawio.png)

## Schemas

Each schema lives in the registry under the domain that owns it, and applications reference it by name and version (`Order`, version 3) instead of pasting it into their code. Copying looks harmless. Yet the copy stops evolving with its source, and the estate quietly gains a second version of the contract that no compatibility check ever sees.

![Schemas are referenced from the registry, never copied](/img/diagrams/407-foundation-schemas.drawio.png)

## Repository layout

```text
connectors/
  cnx-erp/          routes, mapping between ERP format and published language
  cnx-wms/
flows/
  sales-flow/       order.create, order.cancel
  logistics-flow/
entries/
  web-api/
  edi-gateway/
foundation/
  kamelets/         reusable technical building blocks
  schemas/          published languages (registry)
  starter/          errors, correlation, metrics
```

Open the repository and the model is visible. `connectors/`, `flows/` and `entries/` say each component's role, and the directory name says its system, domain or channel. Every directory has an owner who approves its changes. Because the access policies of a component sit in its own directory, asking for access to `cnx-erp` means opening a pull request that the ERP team reviews.

![The repository follows the roles of the model](/img/diagrams/408-foundation-repository-layout.drawio.png)

## Naming summary

The table sums up the [naming conventions](/naming/) as they apply to this implementation.

| Element | Pattern | Example |
|---|---|---|
| Connector route | `cnx.<system>.<object>.<action>` | `cnx.erp.customer.read` |
| Flow route | `flow.<domain>.<object>.<action>` | `flow.sales.order.create` |
| Entry route | `<marker>.<channel>.<object>.<action>` | `api.web.order.receive`, `gateway.edi.orders.receive` |
| Topic | `<source>.<object>.<event>` | `erp.customer.changed`, `sales.order.created` |
| Consumer group | `<application>.<purpose>` | `catalog-flow.items` |
| Namespace | `<domain>-<layer>` or `system-<system>` | `sales-flows`, `system-erp` |

## How components talk

| Situation | Mechanism |
|---|---|
| Inside one application | `direct:` endpoints between routes |
| Synchronous, between applications | Internal REST through the mesh |
| Asynchronous | Kafka topics |
| Technical reuse | Kamelets |

![Three ways for components to talk](/img/diagrams/409-foundation-how-components-talk.drawio.png)

## See also

- [Kubernetes, GitOps and policies as code](/reference-implementation/kubernetes-gitops-and-policies)
- [Component boundaries per role](/model/component-boundaries)
- [Onboarding a new carrier](/case-studies/onboarding-a-carrier)
