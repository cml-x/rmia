---
title: "Naming Projects, Repositories, Namespaces and Environments"
sidebar_label: "Projects and environments"
sidebar_position: 5
description: "Repositories laid out by role, namespaces by domain and layer, labels on every resource, and environments carried by the platform, never by component names."
keywords: ["naming conventions", "integration naming", "Kafka topic naming", "Apache Camel route naming", "integration catalog", "integration architecture"]
image: /img/previews/naming.png
---

Written once, a component name then turns up in a repository, a namespace, a pipeline, a deployment and an environment. Each of those has naming habits of its own, usually inherited from a tool rather than chosen. Here they are set so that the component name passes through all of them unchanged ([N7](/naming/naming-rules#n7--one-name-per-element-everywhere)) and so that the environment never leaks into it.

![The component name passes unchanged from the repository to the running deployment](/img/diagrams/488-naming-name-path.drawio.png)

## Projects and repositories

Organize integration work by domain and by role, the way the model divides responsibilities. Two layouts work. Which one depends on how many teams commit.

| Layout | Repository names | Suits |
|---|---|---|
| One repository per domain | `integration-sales`, `integration-billing`, plus `integration-systems` for the connectors | A few teams, each owning a domain and its flows |
| One repository per component | `sales-flow`, `cnx-orion-sales`, `web-api` | Many teams, independent release rhythms, strict ownership |

In both, a directory or a repository has exactly the component's name, so that the path of a file says which component it belongs to.

The [common foundation](/reference-implementation/common-foundation) shows the first layout, with `connectors/cnx-orion/`, `flows/sales-flow/`, `entries/web-api/`, and `foundation/` for what every component inherits.

A project in the sense of a delivery project ("new web shop", "ERP 2027") never gives its name to a repository or a component. Projects end. What they delivered stays, and must be found by what it does; a project code belongs in the change requests and in the catalog history.

![A delivery project produces components; it does not name them](/img/diagrams/489-naming-repositories.drawio.png)

## Namespaces

Components run in namespaces named after their domain and their layer, as the [Kubernetes reference implementation](/reference-implementation/kubernetes-gitops-and-policies) sets them: `sales-flows`, `web-entries`, and `system-<system>` for the connectors of a system (`system-orion`). Grouping by namespace follows what one team owns and what shares one network policy, hence ownership and the locks around a system, never an application or a project.

| Namespace | Holds | Why this grouping |
|---|---|---|
| `system-orion` | `cnx-orion-sales`, `cnx-orion-finance`, `cnx-orion-stock` | The ERP is visible from this namespace only, and its credentials live there |
| `sales-flows` | `sales-flow`, `sales-returns-flow` | One owner, one set of access rules toward the connectors |
| `web-entries` | `web-api` | The only namespace reachable from the internet gateway |

![Namespaces follow the domain, the layer and the locks around each system](/img/diagrams/490-naming-namespaces.drawio.png)

## Subsidiaries on a group platform

A group often runs one integration platform for all its subsidiaries, where the platform team owns the clusters, the foundation and the policies, and each subsidiary or domain team owns its components. Namespaces and repositories then have to say two things, the domain and, where it matters, the entity.

The same test as for component names applies. A subsidiary with its own systems and its own team gets its own namespaces, with the qualifier of its system or domain codes, such as `system-orion-fr` for the connectors of the French ERP instance and `sales-fr-flows` for the flows the French team owns. Group domains shared by every entity stay in plain namespaces (`catalog-flows`, `system-orion` for a global ERP), because nothing in them differs by entity.

| Organization | Namespaces | Repositories |
|---|---|---|
| Domains shared across the group | `sales-flows`, `system-orion` | One per domain, owned by the group domain team |
| Subsidiary with its own systems and team | `system-orion-fr`, `sales-fr-flows` | `integration-fr`, or one per component, owned by the subsidiary |
| Platform shared by all | `kafka`, `gateway`, `policies` | `integration-platform`, owned by the platform team |
| Same components in several regions | Same namespace names in each regional cluster | Unchanged, with one source and several deployments |

Clusters carry the region and the environment, never the entity, as in `integration-emea-prod` and `integration-apac-prod`. A subsidiary that must run on its own cluster for legal reasons gets a cluster named after it (`integration-acq-prod`), and the names inside the cluster do not change.

![A group platform with shared domains, subsidiary namespaces and regional clusters](/img/diagrams/454-naming-group-platform.drawio.png)

## Labels on every resource

Can a name carry everything a tool needs to group, filter and check? It cannot, so every deployment, topic declaration and access declaration also carries a fixed set of labels, valued from the controlled vocabularies of the catalog. On the Kubernetes page of the reference implementation, five of them are mandatory:

| Label | Value | Example |
|---|---|---|
| `domain` | Domain code | `sales` |
| `layer` | Role, one of `entry`, `flow`, `connector` | `connector` |
| `owner` | Owning team, as recorded in the catalog | the ERP team's identifier |
| `chain-id` | Code of the chain when the component serves one chain | `SAL-012` |
| `criticality` | Level of service agreed for the chain | `high` |

Connectors add a `system` label with the application code and a `role` label with the role code, and groups add `entity`, `country` or `business-line` labels where the catalog needs them, valued from the same vocabularies as the qualifiers. Labels are where deployment scope lives; names keep only what differs. Admission policies refuse a resource whose labels are missing or whose values are not in the vocabularies ([F2](/principles/f-governance)), which keeps names and labels honest at the moment they enter the cluster.

![Five labels on every resource, checked at admission against the vocabularies](/img/diagrams/491-naming-labels.drawio.png)

## Environments

An environment is a property of where a component runs, never of what it is. `sales-flow` is called `sales-flow` in development, in acceptance and in production; what differs is the cluster (or the namespace set), the configuration and the credentials. A name such as `sales-flow-prod` forces a different name per environment, breaks [N7](/naming/naming-rules#n7--one-name-per-element-everywhere) and makes the promotion of a release a renaming exercise.

| Element | Carries the environment? | Where the environment is |
|---|---|---|
| Component, deployment, route | Never | The cluster it runs in |
| Kafka topic, consumer group, user | Never | The Kafka cluster of the environment |
| Kubernetes cluster | Yes | `integration-prod`, `integration-acc` |
| DNS name of an entry | Yes, for non-production | `api.acc.example.com` beside `api.example.com` |
| Configuration and secrets | Yes | Per-environment values of the same keys |

Sometimes two environments must share a cluster. Then the platform adds the environment around the name (a namespace suffix, a topic prefix set by the deployment), and the component's own configuration keeps the plain names.

![The same names in every environment; only the clusters differ](/img/diagrams/492-naming-environments.drawio.png)

## See also

- [Common foundation](/reference-implementation/common-foundation)
- [Kubernetes, GitOps and policies as code](/reference-implementation/kubernetes-gitops-and-policies)
- [Naming rules for integration components](/naming/naming-rules)
- [Codification of integration chains](/naming/codification-of-integration-chains)
