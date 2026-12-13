---
title: Summary of the Three Roles and the Event Bus
sidebar_position: 0
description: "The three roles of the RMIA model, entry, business flow and connector, and the event bus that links them, each with what it does and what it protects."
keywords: ["integration architecture", "layered integration model", "entries", "business flows", "connectors", "event bus"]
image: /img/previews/model.png
---

![Three roles and one transport](/img/diagrams/150-roles-and-transport.drawio.png)

Without rules, each new need creates a direct link between two systems, and soon no one can say who depends on what. The model answers with three roles and one transport.

| Role | What it does | What it protects |
|---|---|---|
| **Entry** | Receives what an external emitter sends and translates it into the published language of a domain. It makes no business decision. | The rest of the estate, from an external format |
| **Business flow** | Carries the logic of a business process of a domain. It handles published languages only, never an external format. | The coherence of a process |
| **Connector** | Gives access to a coherent set of objects of a system, translates to and from its format, and publishes its changes. It makes no business decision. | A system |
| **Event bus** | Durable, asynchronous transport between those who publish and those who subscribe. | The availability of each domain from the others |

Each role is detailed in the [Layered Overview of the Model](/model/layered-overview/). The conditions under which the model pays off, and the meaning of must, should and may, are set out in [Scope, assumptions and normative terms](/model/scope-and-assumptions/).
