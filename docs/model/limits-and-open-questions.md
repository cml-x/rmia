---
title: Limits, Trade-offs and Open Questions
sidebar_position: 8
description: "The thirteen open questions of the model, from the cost of double translation to AI agents across domains, with the current position on each."
keywords: ["integration architecture", "layered integration model", "entries", "business flows", "connectors", "event bus"]
image: /img/previews/model.png
---

Every choice in the model has a cost. Listed here are the ones critics will reach for first, each with today's position and the question still open. Anyone who wants to contribute should start here (see [Proposing a change to the model](/contributing/proposing-a-change)).

A model without stated limits can only be adopted or rejected. Discussion needs handles. So RMIA numbers its limits the way it numbers its principles, and a field note can say "this answers Q4" without ambiguity.

![Thirteen open questions, by subject](/img/diagrams/204-open-questions-map.drawio.png)

## Summary

| # | Subject | Current position | Open question |
|---|---|---|---|
| Q1 | Cost of the double translation | Always two translations (external format → published language → system), at the price of extra development and latency | Below which threshold (a single consumer, stable systems) would a documented direct link be more reasonable? |
| Q2 | Eventual consistency | Asynchronous by default ([C2](/principles/c-circulation)) accepts temporary gaps, caught up by reconciliation ([E6](/principles/e-reliability)) | Which processes require immediate consistency (payment, reservation of scarce stock), and does the model treat them explicitly enough? |
| Q3 | Boundary between business and technical rules | The heuristic of [A1](/principles/a-separation-of-responsibilities) says that if the business may want to change it, it is a business rule | Where do unit conversion, price rounding or line filtering belong? Is the heuristic enough? |
| Q4 | Objects shared between domains | One published language per domain ([B2](/principles/b-contracts-and-data)), reference version published by the master system | Who owns an object such as the customer when no system is clearly the master? Is a dedicated reference-data domain needed? |
| Q5 | Orchestration against choreography | Orchestration inside a domain, choreography between domains | How does an end-to-end chain that crosses five domains through events stay readable? Is traceability ([F3](/principles/f-governance)) enough? |
| Q6 | Governance bottleneck | A design authority limited to decisions that cannot be automated ([F2](/principles/f-governance)) | From how many flows and teams must that authority itself be split by domain? |
| Q7 | Systems that impose their way of integrating | A hosted service that pushes notifications (webhooks) is handled by its connector | Does receiving these notifications belong to the connector (a data change) or to an entry (an external stimulus)? The current position is the connector, because the emitter is a system the organization is a customer of. |
| Q8 | Size of the organization | The [assumptions](/model/scope-and-assumptions) suppose several systems and several teams | Which minimal subset of principles should a small organization keep, without losing the ability to grow? |
| Q9 | Semantic contracts | [B3](/principles/b-contracts-and-data) and contract tests check the form of messages | How can a change of meaning without a change of form be detected, such as an "amount" field that moves from net to gross? |
| Q10 | Agents that orchestrate across domains | An AI agent outside the estate is an emitter; inside, it holds the role of one business flow in one domain | When an agent drives operations of several domains in one conversation, who owns the process it carries, and where are its waits and compensations? |
| Q11 | Replay of a processing that contains inference | Replay reuses the recorded output of the model ([E1](/principles/e-reliability)) | How long are outputs kept, and what is replayed when the recorded output was itself the error? |
| Q12 | Delegated identity | Each call of an agent carries the identity of the agent and of the person or organization it acts for | The model has no principle on identity and security. Should it gain one, and what does it state for a chain of agents that delegate to each other? |
| Q13 | Model services as systems | A model service is a technical resource of the component that calls it, declared as an access | Should a model service be reached through a connector ([A3](/principles/a-separation-of-responsibilities)) once several components use it, or once it holds data of the estate? |

Each question is developed below with the position the model takes today, why it takes it, what would make it change, and the evidence that would help.

## Q1 · Cost of the double translation

![Q1 · Two translations where a direct mapping would be shorter](/img/diagrams/205-q1-double-translation.drawio.png)

**Position.** Every exchange is translated twice, once from the external format into the published language and once from that language into the format of the system. A partner file bound for the ERP passes through an entry and a connector. A direct mapping would be shorter. The model still refuses it.

**Why.** Thanks to the second translation, the system and the partner can each be replaced without touching the other ([A1](/principles/a-separation-of-responsibilities), [A2](/principles/a-separation-of-responsibilities)). It pays for itself at the first replacement, and again with each new consumer of the same data.

**What would change it.** A class of exchanges where neither side is ever replaced and no second consumer ever appears, documented over several years, would argue for a documented direct link as an accepted derogation.

**Evidence wanted.** The delivery time and the latency added by the published language on single-consumer chains, set against the number of those chains that later gained a consumer or lost a system.

## Q2 · Eventual consistency

![Q2 · A copy lags behind its master, and reconciliation measures the gap](/img/diagrams/206-q2-eventual-consistency.drawio.png)

**Position.** Reference data and exchanges between domains circulate as events ([C2](/principles/c-circulation)). For a short time a copy may lag behind its master; reconciliation measures the gaps ([E6](/principles/e-reliability)).

**Why.** With synchronous reads, every domain hangs on the availability of every master. And each read lands on a core system.

**What would change it.** Some processes cannot afford a gap of even a few seconds, because reconciliation comes too late (a payment authorized twice, the last unit of a scarce item sold to two customers). For them the model keeps the synchronous call, justified in the catalog. Should the model list such processes by name? That is the open point.

**Evidence wanted.** Incidents caused by a lagging copy, with the delay that caused them and the process concerned.

## Q3 · Boundary between business and technical rules

![Q3 · Where a rule belongs](/img/diagrams/207-q3-business-or-technical-rule.drawio.png)

**Position.** A rule belongs to the business flow when a person from the business may want to change it ([A1](/principles/a-separation-of-responsibilities)). Everything else may stay in an adapter.

**Why.** The heuristic puts each rule where the person who changes it can find it, and keeps adapters free of decisions.

**What would change it.** Repeated cases where the heuristic hesitates. Unit conversion, price rounding and the filtering of lines a system rejects are the usual suspects; each is technical in one organization and a business choice in the next.

**Evidence wanted.** Rules that moved from an adapter to a flow, or back, with the reason, and the cost of the move.

## Q4 · Objects shared between domains

![Q4 · The customer, when no system is clearly its master](/img/diagrams/208-q4-shared-objects.drawio.png)

**Position.** Each domain has its published language ([B2](/principles/b-contracts-and-data)). A shared object such as the customer may have one representation per domain; its master system publishes the reference version.

**Why.** One enterprise-wide customer model ends as a compromise. Every domain suffers it. Nobody owns it.

**What would change it.** Estates where the customer has no clear master (contacts in the CRM, billing accounts in the ERP, logins in the web shop). A reference-data domain with its own master and its own flow may then be needed. When exactly, the model does not yet say.

**Evidence wanted.** Organizations that created such a domain, or refused to, and what followed.

## Q5 · Orchestration against choreography

![Q5 · A chain that crosses five domains through events](/img/diagrams/209-q5-choreography-across-domains.drawio.png)

**Position.** Inside a domain, one business flow orchestrates the steps. Between domains, flows answer each other's events. The chain stays visible through its correlation identifier ([F3](/principles/f-governance)).

**Why.** Orchestration across domains would make one domain depend on the availability and the release pace of the others, and would place a rule of one domain in the flow of another.

**What would change it.** Chains that cross many domains and become impossible to follow or to change, even with complete traces. Some organizations add a process view that observes the chain without driving it; the model could describe that view.

**Evidence wanted.** The number of domains a chain crosses before operators lose track of it, and the tools that helped.

## Q6 · Governance bottleneck

![Q6 · What machines check does not wait for the design authority](/img/diagrams/210-q6-governance-bottleneck.drawio.png)

**Position.** Rules that machines can check are checked by machines; the design authority handles only new systems, changes to published languages and derogations ([F2](/principles/f-governance)).

**Why.** Manual governance slows teams. Slowed teams work around it.

**What would change it.** A queue of decisions that grows faster than the authority can handle. Beyond some size, the authority may need to be split by domain, with a central role kept for systems and cross-domain languages.

**Evidence wanted.** The number of flows, teams and decisions per month at which a single authority started to delay deliveries.

## Q7 · Systems that impose their way of integrating

![Q7 · A hosted service that pushes notifications](/img/diagrams/211-q7-hosted-services.drawio.png)

**Position.** A hosted service that pushes notifications when its objects change is reached through its connector, which receives the notifications as data changes of that system.

**Why.** The organization is a customer of the service, and the service is a system in the sense of the model. Its notifications describe changes of its own objects, which is what a connector publishes.

**What would change it.** Services whose notifications carry requests rather than changes, such as a marketplace that sends orders. Those look like an emitter, and an entry may fit better.

**Evidence wanted.** Hosted services integrated each way, with the boundary chosen and whether it held.

## Q8 · Size of the organization

![Q8 · A possible start for a small organization](/img/diagrams/212-q8-size-of-the-organization.drawio.png)

**Position.** The model assumes several heterogeneous systems, several teams, a long life and a need for traceability ([scope and assumptions](/model/scope-and-assumptions)).

**Why.** Each part of the model guards against a problem that shows up only past some scale. Below that scale, the guard costs more than the problem.

**What would change it.** A tested subset for small organizations. A plausible start, still to be confirmed by cases, keeps the single access to each system ([A3](/principles/a-separation-of-responsibilities)), the direction of calls ([C1](/principles/c-circulation)), replayable processing ([E1](/principles/e-reliability)) and the absence alert ([D3](/principles/d-triggering)), and adds the rest as teams and systems are added.

**Evidence wanted.** Small organizations that applied part of the model, which parts they kept, and what it cost them to add the others later.

## Q9 · Semantic contracts

![Q9 · A change of meaning that no check of form can see](/img/diagrams/213-q9-semantic-contracts.drawio.png)

**Position.** Compatibility checks and contract tests verify the form of messages ([B3](/principles/b-contracts-and-data)). A change of meaning without a change of form is treated as breaking and gets a new version.

**Why.** No automatic check notices an amount moving from net to gross. Calling every change of meaning breaking keeps consumers safe; the price is a few versions (`v2`, `v3`) that a better check would have spared.

**What would change it.** A way to state meaning in the contract that machines can check, for instance units and currencies as types, reference values carried with the data, or examples that consumers verify.

**Evidence wanted.** Incidents caused by a change of meaning, how long they went unnoticed, and how they were finally detected.

## Q10 · Agents that orchestrate across domains

![Q10 · Three valid calls by an agent, and a process without an owner](/img/diagrams/214-q10-agents-across-domains.drawio.png)

**Position.** An AI agent outside the estate is an emitter and reaches it through an entry. An agent that carries a process holds the role of a business flow, in one domain, with every obligation of that role ([where AI agents fit](/ai-and-agents/where-ai-agents-fit)).

**Why.** Between domains the model prefers choreography (Q5), so that no domain depends on the pace of another and no rule of one domain lives in the flow of another.

**What would change it.** An assistant that books a delivery, changes an order and issues a credit note in one conversation orchestrates three domains from outside. Each call is conformant, and the process as a whole has no owner in the estate, so if the third call fails, nothing compensates the first two. The model may need to say that such a sequence is declared as a business flow of its own, or to describe a role for a process that spans domains.

**Evidence wanted.** Incidents where a sequence of valid calls by an agent left the estate in an inconsistent state, and how the organization found the owner.

## Q11 · Replay of a processing that contains inference

![Q11 · A replay reuses the recorded output of the model](/img/diagrams/215-q11-replay-with-inference.drawio.png)

**Position.** The output of each inference is recorded, and a replay reuses it. Asking the model again is a new decision with its own trace ([model inference inside a component](/ai-and-agents/model-inference-inside-a-component)).

**Why.** [E1](/principles/e-reliability) promises that a replay has no second effect. A model that answers differently the second time breaks that promise silently, with no error anywhere.

**What would change it.** Replays whose purpose is to correct a wrong output. Reusing the record repeats the error, and asking again changes results that other components already consumed. The model does not yet separate a technical replay from a business correction, which may deserve its own trigger and its own event.

**Evidence wanted.** How long recorded outputs were needed in practice, their storage cost, and cases where a replay had to produce a different result.

## Q12 · Delegated identity

![Q12 · Which identity arrives at the end of a chain of delegations](/img/diagrams/216-q12-delegated-identity.drawio.png)

**Position.** An agent acts for someone. Each call carries the identity of the agent and of the person or organization behind it, and both appear in the trace ([F3](/principles/f-governance)).

**Why.** Drop the second identity and every action is attributed to a program. Who asked? No access rule could tell.

**What would change it.** The six families contain no principle on identity, authorization or the protection of data. Access is treated through ownership ([A4](/principles/a-separation-of-responsibilities)), the single access point ([A3](/principles/a-separation-of-responsibilities)) and declaration ([F1](/principles/f-governance)). That was thin before agents, and agents make it visible. An agent that delegates to another agent, which calls a tool for a customer, needs a rule the model does not give. A seventh family on security is a candidate change.

**Evidence wanted.** Access rules that organizations had to write for agents and could not derive from the existing principles.

## Q13 · Model services as systems

![Q13 · A model service as a declared access, or behind a shared component](/img/diagrams/217-q13-model-services.drawio.png)

**Position.** A model service called by a component is a technical resource of that component, like a database or a document store. It is declared in the catalog as an access, with an owner, a quota and the classes of data allowed to leave.

**Why.** A system, in the sense of the model, is the master of business objects. A model service holds none, so the single access point of A3 has no object to protect there. Requiring a connector would also force an entry that extracts with a model to call a connector, which [C1](/principles/c-circulation) forbids.

**What would change it.** Model services that keep data of the estate, through fine-tuning, memory or a retrieval index, start to hold copies in the sense of [B4](/principles/b-contracts-and-data). Several components sharing one service also meet the problems a connector solves, which are quotas per caller and a single place to change provider. A shared inference component, with its own role or as a connector, may then be the better answer.

**Evidence wanted.** Estates that centralized access to models and those that did not, with what each cost at the first change of provider.

## What would make the model change

![From the field to the model](/img/diagrams/42-field-note-loop.drawio.png)

A principle comes up for review when real cases show that it costs more than it protects, or when derogations keep bypassing it ([F6](/principles/f-governance)). The register of derogations thus doubles as the instrument of the model's evolution.

Answers enter the model the usual way. One or more [field notes](/field-notes/how-to-write-a-field-note) come first, then a proposal that the maintainers decide on. An answered question keeps its identifier (Q2 stays Q2), now with the answer and its date, so older references still resolve.

## See also

- [Field notes](/field-notes)
- [A direct access request that was refused](/case-studies/refused-direct-access)
- [Proposing a change to the model](/contributing/proposing-a-change)
