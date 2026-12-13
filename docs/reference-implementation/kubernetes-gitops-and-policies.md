---
title: Kubernetes, GitOps and Policies as Code
sidebar_position: 11
description: "Kubernetes, GitOps with Argo CD, policies as code with Kyverno or OPA, and the five locks that keep the ERP reachable by its connector only."
keywords: ["Apache Camel", "Apache Kafka", "Kubernetes", "service mesh", "API gateway", "GitOps"]
image: /img/previews/reference-implementation.png
---

Kubernetes is where every component runs and how they are organized. GitOps and policies as code turn it into the tool of governance, where every connection is declared, checked automatically and traceable. What is not in Git cannot be deployed.

![Git, policies and the five locks toward the ERP](/img/diagrams/39-kubernetes-gitops.drawio.png)

## Concepts

- **Declarative infrastructure.** The desired state is described; the platform reaches it and keeps it.
- **GitOps.** Git is the source of truth. A tool such as Argo CD aligns the cluster on Git continuously.
- **Policy as code.** Governance rules are code run at each deployment, with Kyverno or OPA Gatekeeper.
- **Defense in depth.** Several independent locks, so that getting around one is not enough.

## Organization

- One namespace per domain and per layer, for example `system-erp`, `sales-flows` and `web-entries`.
- The labels `chain-id`, `domain`, `layer`, `owner` and `criticality` are mandatory on every deployment.
- A Kubernetes `NetworkPolicy` that denies outgoing traffic by default, in addition to the mesh.
- By access rights, only the owning team changes its namespace and only the platform team changes shared network resources.

![One namespace per domain and per layer, five labels on every deployment](/img/diagrams/410-k8s-namespaces-and-labels.drawio.png)

## From a change to the cluster

1. A team proposes a change in Git, with code, declarations, access policies and catalog entry together.
2. The owner of each element touched approves the pull request.
3. Policies check the change. A deployment that breaks a rule is refused, with the rule it breaks.
4. Argo CD applies the change to the cluster and keeps the cluster aligned, so a change made by hand is reverted.
5. The catalog is generated from Git and the labels, so it is up to date with what runs.

This is [F1](/principles/f-governance) made mechanical, since declaring is the only way to deploy.

![From a change in Git to the cluster](/img/diagrams/411-k8s-change-to-cluster.drawio.png)

## Automatic policies

| Policy | Principle |
|---|---|
| Refuse a deployment without the mandatory labels | [A4](/principles/a-separation-of-responsibilities), [F1](/principles/f-governance) |
| Refuse `hostNetwork: true` and disabling the mesh sidecar, unless a documented exception exists | [A3](/principles/a-separation-of-responsibilities), [C1](/principles/c-circulation) |
| Refuse an ERP secret outside the namespace of its connector | [A3](/principles/a-separation-of-responsibilities) |
| Refuse a Kafka topic without a registered schema | [B3](/principles/b-contracts-and-data) |
| Refuse a scheduled or file trigger without its label and absence window | [D2](/principles/d-triggering), [D3](/principles/d-triggering) |

A documented exception is a derogation ([F6](/principles/f-governance)) that is written, approved and dated, with a review date. The policy reads the register and lets through exactly what it records.

![A deployment is admitted, refused, or admitted by a recorded derogation](/img/diagrams/412-k8s-policy-admission.drawio.png)

## Five locks toward the ERP

The ERP runs outside the cluster. Only its connector may reach it. That rule is enforced by a chain of independent locks, completed by an automatic proof.

| Lock | Tool | Effect |
|---|---|---|
| 1. Close outgoing traffic | Kubernetes `NetworkPolicy` | Pods only reach DNS, the mesh and the egress gateway, including pods without a sidecar |
| 2. Make the ERP invisible | `REGISTRY_ONLY` and a `ServiceEntry` with `exportTo: ["system-erp"]` | The ERP exists for the namespace of its connector only |
| 3. One named passage | Egress gateway and `AuthorizationPolicy` | Only `cluster.local/ns/system-erp/sa/erp-connector` goes out toward the ERP, from a fixed address |
| 4. Keep the locks in place | Access rights and Kyverno or OPA | No one but the platform team creates a `ServiceEntry` or disables a sidecar |
| 5. Close on the ERP side | Firewall and a single technical account | The ERP accepts only the address of the egress gateway and one integration account |

Each lock can fail or be misconfigured. Together, getting around them requires changing the network policy, the mesh configuration, the access rights and the ERP's firewall at once, which no single team can do.

![A call to the ERP from another namespace meets each lock in turn](/img/diagrams/413-k8s-five-locks-attempt.drawio.png)

## The automatic proof

- A non-regression test, run in the pipeline and on a schedule, tries to call the ERP from another namespace. It passes only if the call fails.
- The logs of the egress gateway must show a single source identity toward the ERP. Any other identity raises an alert.
- The inventory of historical point-to-point integrations (direct database access, ETL jobs) is kept, with a migration plan toward the connector.

![The proof is a test that passes only when the call fails](/img/diagrams/414-k8s-automatic-proof.drawio.png)

## See also

- [Single access point to a core system](/patterns/single-access-to-a-core-system)
- [Service mesh for east-west traffic](/reference-implementation/service-mesh)
- [A direct access request that was refused](/case-studies/refused-direct-access)
- [F · Governance](/principles/f-governance)
