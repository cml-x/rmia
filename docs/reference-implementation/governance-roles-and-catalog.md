---
title: Governance Roles, Catalog and Observability
sidebar_position: 12
description: "Roles and RACI, lifecycle of a flow, catalog, criticality classes, observability and the access request circuit of an integration estate."
keywords: ["Apache Camel", "Apache Kafka", "Kubernetes", "service mesh", "API gateway", "GitOps"]
image: /img/previews/reference-implementation.png
---

Governance rests on automatic policies; people only handle the decisions that shape the estate. This page gives the roles, the lifecycle of a flow, the catalog, the classes of criticality, the observability that compares the declared estate with the real one, and the circuit that lets teams reuse what exists.

![Governance through the access request circuit and the observed map](/img/diagrams/40-governance.drawio.png)

## Roles

| Role | Responsibilities |
|---|---|
| Design authority | Approves a new system, changes to the published languages and exceptions to the rules |
| Platform team | Runs Kubernetes, the mesh, Kafka and the gateway; maintains the policies, the starter and the egress |
| Connector owner | Guarantees access to the system; approves access requests by pull request |
| Business owner of a flow | Decides functional changes; receives business alerts |
| Technical owner of a flow | Develops and deploys; receives technical alerts |

![Five roles, and what each one answers for](/img/diagrams/415-governance-roles.drawio.png)

## Responsibilities

Each activity has a single accountable role (A). The owner of an asset decides who accesses it; the platform provides the means, never the business decisions.

R = does the work, A = decides and is accountable, C = consulted, I = informed.

| Activity | Design authority | Platform team | Connector owner | Flow team | Security |
|---|---|---|---|---|---|
| Integrate a new system (new connector) | A | C | R | I | C |
| Add an operation to an existing connector | C | I | A/R | C | I |
| Grant synchronous access to a connector | I | I | A/R | R (request) | C |
| Create a Kafka topic | I | C | A/R (topic of its system) | A/R (topic of its domain) | I |
| Grant read access to a topic | I | I | A (topic owner) | R (request) | C if sensitive data |
| Change the published languages | A | I | C | R (proposal) | C |
| Expose an API outside | C | R (gateway) | I | A | C |
| Maintain policies, starter, Kamelets | C | A/R | C | C | C |
| Open an outgoing path toward an external system | A | R | C | I | C |
| Handle an incident on a flow | I | C (if infrastructure) | C | A/R | I |
| Retire a flow or an access | I | R (cleanup) | C | A | I |

In a small organization one team may hold several roles. The rule is that a name appears in each A cell.

![One accountable role per activity when granting access to a connector](/img/diagrams/416-governance-one-accountable.drawio.png)

## Lifecycle of a flow

1. **Declare** in Git the route, its topics, its mesh access rights, its gateway API and its catalog entry, in the same pull request.
2. **Validate** automatically, with policies, schema compatibility and tests.
3. **Deploy** by GitOps, where Argo CD aligns the cluster, domain by domain.
4. **Observe** traces, metrics, the error queue and the comparison with the declared map.
5. **Retire.** A flow without an owner or without traffic is reviewed, then removed with its access rights and its topics.

![Lifecycle of a flow](/img/diagrams/417-governance-lifecycle-of-a-flow.drawio.png)

## The catalog

The catalog is generated from Git and from the Kubernetes labels, never written by hand. For each flow it gives the source, the target, the trigger, the volume, the criticality, the owners, the systems called and the topics produced and consumed. It answers the questions asked during an incident or a change, such as who uses this operation, what breaks if this system stops and who owns this stream.

![The catalog is generated, and answers the questions of an incident](/img/diagrams/418-governance-catalog.drawio.png)

## Classes of criticality

| Class | Example | Monitoring and recovery |
|---|---|---|
| 1 · Critical | Order capture | Immediate alert, on-call, priority replay |
| 2 · Important | Price synchronization | Alert during working hours, replay within the day |
| 3 · Standard | Statistical export | Daily report, scheduled replay |

The class is a label on the deployment, read by the alerting rules, so a class 1 flow pages its on-call engineer and a class 3 flow appears in the morning report.

![The criticality class routes the alert](/img/diagrams/419-governance-criticality.drawio.png)

## Observability

- A correlation identifier is propagated from the entry to the connector, including in Kafka headers ([F3](/principles/f-governance)).
- OpenTelemetry traces follow a message from end to end.
- The mesh's call graph (Kiali) shows the calls that really happen. A call observed and not declared is a governance anomaly ([F4](/principles/f-governance)).
- One error queue per domain, with replay and an alert to the owner of the flow ([E3](/principles/e-reliability)).

![One identifier from the entry to the connector, through the bus too](/img/diagrams/420-governance-correlation.drawio.png)

## Reusing what exists

The rule is "reuse before creating", which means a new flow starts by searching the catalog for what already exists. An asset can be reused if it is findable, documented, versioned and reachable through a standard request.

| Asset | Example | Owner | How to reuse it |
|---|---|---|---|
| Connector operation | `GET /customers/{id}` on `cnx-erp` | Connector owner | Access request by pull request on the authorization policy |
| Event topic | `erp.item.changed` | Producer of the topic | Read access request by pull request on a `KafkaUser` |
| Published-language schema | Item v3 | Design authority | Reference from the registry, never copied |
| Kamelet | `partner-sftp-source` | Platform team | Configuration in the route, without code |
| Camel starter | `integration-starter 2.x` | Platform team | Template of every new project |
| Policy template | Authorization policy for a connector | Platform team | Copy the template, adapt the sources |

![Reuse before creating starts with the catalog](/img/diagrams/421-governance-reuse-before-creating.drawio.png)

## The access request circuit

1. The requesting team finds the asset in the catalog, whether an operation, a topic or a schema.
2. It opens a pull request in the repository of the owner, which adds its identity to the authorization policy or creates its `KafkaUser`.
3. The pull request states the need in terms of operation or topic, expected volume, criticality and whether data is sensitive.
4. The owner approves, or consults security when sensitive data is involved.
5. The merge deploys the access by GitOps and updates the catalog.

## Access rules

- Least privilege means an access covers precise operations (path and HTTP method) or a precise topic, read-only by default.
- One identity per application, made of a service account and a `KafkaUser`, never shared between teams.
- Every access is named and traceable through its originating pull request, its requester and its date.
- A periodic review each quarter proposes for removal any access without observed traffic.

## Signs of bad reuse

- Two connectors for the same system object.
- A flow that copies a schema instead of referencing it.
- A "private" topic that duplicates an event already published.

![Three signs of bad reuse](/img/diagrams/422-governance-bad-reuse.drawio.png)

## See also

- [F · Governance](/principles/f-governance)
- [Lifecycle of components and contracts](/model/lifecycle-of-components-and-contracts)
- [Shared item master](/case-studies/shared-item-master)
