---
title: Service Mesh for East-West Traffic
sidebar_position: 5
description: "East-west traffic governed with Istio through mutual TLS, deny by default, authorization per operation and controlled egress, with YAML examples."
keywords: ["Apache Camel", "Apache Kafka", "Kubernetes", "service mesh", "API gateway", "GitOps"]
image: /img/previews/reference-implementation.png
---

Inside the cluster, services call each other; some of them also call systems outside it, such as the ERP. The service mesh governs both kinds of traffic. Every call carries an identity, travels encrypted and needs an explicit authorization. Since the network itself enforces these rules, no team has to remember them. The reference implementation uses Istio.

![In the service mesh, every call is identified and allowed explicitly](/img/diagrams/33-service-mesh.drawio.png)

## Concepts

East-west traffic is what flows between internal services; north-south traffic enters through the [API gateway](/reference-implementation/api-gateway). A mesh handles the former with a proxy, the sidecar, running next to each service and applying the rules without any change to the application code. Its stance is zero trust. Being inside the cluster earns a call nothing, and each call proves who it is. That proof is the workload identity, made of a namespace and a service account (`sales-flows` and `sales-flow`, say), carried by a mutual TLS certificate.

![Each call proves the identity of its workload](/img/diagrams/378-mesh-workload-identity.drawio.png)

## Key resources

| Resource | Role |
|---|---|
| `PeerAuthentication` | Enforces mutual TLS in `STRICT` mode, so every call is encrypted and identified |
| `AuthorizationPolicy` | Declares who may call whom. It lives in the namespace of the service that is called |
| `ServiceEntry` | Declares an external destination, such as the ERP. `exportTo` limits the namespaces that see it |
| `Gateway` and `VirtualService` | Route outgoing traffic to the egress gateway |
| Egress gateway | The single, controlled exit toward the outside, with a fixed address |

## Rules

- Mutual TLS in `STRICT` mode across the whole mesh.
- An empty policy (`spec: {}`) in each namespace denies everything by default. Only declared accesses are open.
- With `outboundTrafficPolicy: REGISTRY_ONLY`, only declared external destinations can be reached.
- The `AuthorizationPolicy` lives in the repository of the service that is called. Every access request becomes a pull request approved by its owner ([A4](/principles/a-separation-of-responsibilities)).
- Only the platform team creates `ServiceEntry` resources and configures the egress gateway.

![Everything is denied, then each access is opened by its owner](/img/diagrams/379-mesh-deny-by-default.drawio.png)

## Access per operation

Access is granted per operation (a method and a path) and never to a service as a whole. In the example below, `sales-flow` may read customers and stock and create orders, while `catalog-flow` may only read stock.

```yaml
apiVersion: security.istio.io/v1
kind: AuthorizationPolicy
metadata:
  name: cnx-erp-access
  namespace: system-erp
spec:
  selector:
    matchLabels:
      app: cnx-erp
  action: ALLOW
  rules:
  - from:   # sales flow: read customers and stock, create orders
    - source:
        principals: ["cluster.local/ns/sales-flows/sa/sales-flow"]
    to:
    - operation:
        methods: ["GET"]
        paths: ["/customers/*", "/stocks/*"]
    - operation:
        methods: ["POST"]
        paths: ["/orders"]
  - from:   # catalog flow: read stock only
    - source:
        principals: ["cluster.local/ns/ecommerce-flows/sa/catalog-flow"]
    to:
    - operation:
        methods: ["GET"]
        paths: ["/stocks/*"]
```

Where does this file live? In `system-erp`, the namespace of the connector, and in the ERP team's repository. Should the e-commerce team need one more operation, it proposes a change to the file, and the ERP team approves or refuses it.

![An access covers precise operations, never a whole service](/img/diagrams/380-mesh-access-per-operation.drawio.png)

## Protecting a slow system

Part of the protection of synchronous calls belongs to the mesh as well. Delays and retries are declared in one place only, the mesh or Camel; declared in both, the retries of each level multiply each other ([E4](/principles/e-reliability)).

| Concern | Resource |
|---|---|
| Maximum delay and retries | `VirtualService`: `timeout`, `retries` |
| Protection against a slow system | `DestinationRule`: `connectionPool`, `outlierDetection` |

```yaml
apiVersion: networking.istio.io/v1
kind: DestinationRule
metadata:
  name: cnx-erp
  namespace: system-erp
spec:
  host: cnx-erp.system-erp.svc.cluster.local
  trafficPolicy:
    connectionPool:
      http:
        http1MaxPendingRequests: 50
    outlierDetection:
      consecutive5xxErrors: 5
      interval: 30s
      baseEjectionTime: 60s
```

These figures are examples (50 pending requests, ejection after 5 errors) and have to be calibrated on what the ERP really absorbs. Along a chain of calls, delays shrink from the entry to the connector. The inner call then gives up first, and its error reaches a caller still able to handle it.

![With a slow system, pending calls are bounded, failing instances set aside](/img/diagrams/381-mesh-slow-system.drawio.png)

## Leaving the cluster

Outside the cluster runs the ERP, and only its connector may reach it. Three mesh mechanisms see to that:

1. `REGISTRY_ONLY` makes every undeclared destination unreachable.
2. The `ServiceEntry` of the ERP is exported to the `system-erp` namespace only, so for every other namespace the ERP does not exist.
3. The egress gateway lets out only the identity of the ERP connector, with a fixed address that the ERP's firewall accepts.

These are three of the five locks described in [Kubernetes, GitOps and policies as code](/reference-implementation/kubernetes-gitops-and-policies).

![Three mechanisms on the way out of the cluster to the ERP](/img/diagrams/382-mesh-egress.drawio.png)

## What the mesh shows

Every call crosses a sidecar, so the mesh knows the call graph as it really is. Compared with the declared map ([F4](/principles/f-governance)), it shows two kinds of drift. A call observed but never declared is a governance anomaly. An access declared but unused for a quarter is proposed for removal.

![The observed call graph against the declared map](/img/diagrams/383-mesh-observed-graph.drawio.png)

## See also

- [C · Circulation](/principles/c-circulation), C1
- [Single access point to a core system](/patterns/single-access-to-a-core-system)
- [A direct access request that was refused](/case-studies/refused-direct-access)
