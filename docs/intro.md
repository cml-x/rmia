---
title: "RMIA, the Reference Model for Integration Architecture"
sidebar_position: 1
slug: /
description: "RMIA is an open reference model for integration architecture, with roles, 29 principles, patterns, case studies and a reference implementation, under CC BY 4.0."
keywords: ["integration architecture", "reference model", "enterprise integration", "integration principles", "integration patterns"]
image: /img/previews/home.png
hide_table_of_contents: true
---

RMIA, the Reference Model for Integration Architecture, is an open model. It defines how heterogeneous systems exchange data and trigger processing in a way that stays readable, can evolve, and can be governed. The model sets roles, directions of circulation and responsibilities, and prescribes no product.

![Yam carries a message through an entry, a business flow and a connector, to a system](/img/illustrations/crossing-the-roles.svg)

## Where to start

<div className="start-gallery">

- [Understand the model](/model/layered-overview/)
  What each role of the model does, and why synchronous calls go in one direction only.
- [Apply the principles](/principles/)
  Twenty-nine rules in six families, each with its usual violation and the way to verify it.
- [Review a chain before production](/model/conformance-checklist/)
  Seventeen checks to run on a chain, each with the evidence to ask for.
- [Reuse a pattern](/patterns/)
  Requests, events, files, schedules, waits and partners, each solved once with its forces.
- [Follow a real case](/case-studies/)
  Eight situations worked through step by step, from EDI orders to replacing the ERP.
- [Name what you build](/naming/naming-rules/)
  Seven naming rules, then their use for Kafka, REST, EDI, SAP, queues and files.
- [Build it with open source](/reference-implementation/)
  One realization with Apache Camel, Apache Kafka, Kubernetes, a service mesh and an API gateway.
- [Place AI agents](/ai-and-agents/where-ai-agents-fit/)
  Where an agent sits in the model, and why it reaches systems through an entry like any other caller.

</div>

## How the model divides the work

![Three roles and one transport](/img/diagrams/150-roles-and-transport.drawio.png)

Without rules, each new need creates a direct link between two systems, and soon no one can say who depends on what. The model answers with three roles and one transport.

| Role | What it does | What it protects |
|---|---|---|
| **Entry** | Receives what an external emitter sends and translates it into the published language of a domain. It makes no business decision. | The rest of the estate, from an external format |
| **Business flow** | Carries the logic of a business process of a domain. It handles published languages only, never an external format. | The coherence of a process |
| **Connector** | Gives access to a coherent set of objects of a system, translates to and from its format, and publishes its changes. It makes no business decision. | A system |
| **Event bus** | Durable, asynchronous transport between those who publish and those who subscribe. | The availability of each domain from the others |

The conditions under which the model pays off, and the meaning of must, should and may, are set out in [Scope, assumptions and normative terms](/model/scope-and-assumptions/). RMIA is published under CC BY 4.0 and maintained in the open; to propose a change, a pattern, a case study or a field note, see [Contributing](/contributing/).
