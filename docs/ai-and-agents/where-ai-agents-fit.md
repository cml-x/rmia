---
title: Where AI Agents Fit in the Integration Model
sidebar_position: 1
description: "An AI agent takes one of three places in the integration model, as an emitter behind an entry, as inference inside a component, or as a business flow."
keywords: ["AI agents", "agentic integration", "integration architecture", "tool access for agents", "LLM in integration", "Model Context Protocol"]
image: /img/previews/ai-and-agents.png
---

Call an AI agent any program that lets a language model choose its next action (which operation to call, with which arguments). Such programs now show up at both ends of integration chains. Some send requests from outside, as a person or a partner would. Others sit inside the estate, where teams put inference into the components that translate and decide.

No fourth role is needed for them. Each agent takes one of three places the model already defines, and the rules of that place apply in full. Below come the three places, what an agent may never be, and then where the model holds and where it strains.

![An agent outside reaches the estate through an entry; inference inside a component keeps the role of that component; an agent that runs a process is a business flow](/img/diagrams/50-agents-in-the-model.drawio.png)

## What agents change for integration

An agent is not a new kind of system. What is new is the way it behaves as a caller, and each of its traits meets a rule the model already has.

| Trait of an agent | Why it matters to integration | What the model already provides |
|---|---|---|
| It chooses its calls at run time | The sequence of calls is not known when the access is granted | Contracts per operation ([B1](/principles/b-contracts-and-data)), one direction for calls ([C1](/principles/c-circulation)), declared accesses ([F1](/principles/f-governance)) |
| It retries and rephrases | The same intention may arrive several times, in different words | Business idempotency keys ([E1](/principles/e-reliability)) |
| It is not deterministic | The same input can produce a different output tomorrow | Validation at the border, contracts that state the allowed outcomes |
| It reads text it did not write | A document, an e-mail or a web page can contain instructions aimed at the agent | Entries validate and reject; content stays data and never becomes a command |
| It does not tire | It produces volumes no person would | Quotas per caller at the connector, declared volumes ([D2](/principles/d-triggering)) |
| It acts for someone | The estate must know both the agent and the person behind it | Named owners ([A4](/principles/a-separation-of-responsibilities)); the model says little about delegated identity, see [Q12](/model/limits-and-open-questions) |

## Three places for an agent

### An agent outside the estate is an emitter

A customer's assistant placing an order, a partner's agent asking for a delivery status and an internal assistant answering employees each send requests the organization does not fully control. By definition that makes each one an emitter. Emitters reach the estate through an entry.

![A robot-like traveller hands a request to the entry gate, where Yam takes it; the traveller does not pass the wall](/img/illustrations/agent-at-the-gate.svg)

Nothing sets the entry for agents (`assistant-mcp` in the examples) apart from other entries, and like them it has a contract and an owner. It exposes operations stated in the published language, validates every call, and rejects what is invalid with a reason the agent can act on. Behind it, the request follows the usual path (`sales-flow`, then `cnx-erp`, then the ERP for a return), as [agent tool access through an entry](/ai-and-agents/agent-tool-access-through-an-entry) details.

Never is a connector handed to an agent as a tool. [C1](/principles/c-circulation) already forbids an entry from calling a connector, and the single access point of [A3](/principles/a-separation-of-responsibilities) exists to keep callers away from the system. Take an agent that writes its own SQL against the ERP. However capable it is, that is exactly the direct access the model was written to prevent.

![An agent outside the estate is an emitter like any other](/img/diagrams/423-agent-as-emitter.drawio.png)

### Inference inside a component keeps the role of the component

Inside a component it owns, a team places a model, so that an entry extracts an order from an e-mail or a business flow classifies a claim. Role, owner and contract stay as they were. The model is part of the implementation, invisible to consumers of the contract. Two rules of the role do get harder with inference. [A1](/principles/a-separation-of-responsibilities) wants an adapter to translate without deciding, yet a model that fills a missing field with a plausible value has decided. [E1](/principles/e-reliability) wants every processing to be replayable, yet a replay that asks the model again may get another answer. [Model inference inside a component](/ai-and-agents/model-inference-inside-a-component) treats both.

![The contract does not show inference inside a component](/img/diagrams/424-inference-keeps-the-role.drawio.png)

### An agent that runs a process is a business flow

Some agents carry a process from end to end. They handle a claim, prepare a quotation, chase a late delivery; in doing so they decide, which puts them in the role of a business flow, with every obligation that comes with it.

| Obligation of a business flow | What it means for an agent |
|---|---|
| It belongs to one domain and has an owner | A team answers for what the agent does; the agent itself is never the owner |
| It calls connectors through their contracts | Its tools are the declared operations of connectors, and nothing else |
| It never calls another flow synchronously | It does not drive the flows of other domains; it publishes events and reacts to theirs |
| Its waits are persisted with a deadline ([E5](/principles/e-reliability)) | The memory of the agent is not a wait. A pending approval or acknowledgment is recorded outside the agent, with an owner |
| Its compensations are defined ([E4](/principles/e-reliability)) | The agent chooses among compensations written in advance; it does not invent one during an incident |
| Its decisions can be traced ([F3](/principles/f-governance)) | Each decision is recorded as a fact, with the inputs it used |

Can it not meet them? Then it stays outside, as an emitter, and the entry and the flows behind it carry those obligations instead.

![An agent that runs a process takes the obligations of a business flow](/img/diagrams/425-agent-as-business-flow.drawio.png)

## Choosing the place

| Situation | Place | Rules that apply first |
|---|---|---|
| The agent belongs to a customer, a partner or another organization | Emitter | Entry contract, validation, quotas |
| The agent is internal and helps a person who stays responsible for the action | Emitter | Entry contract, identity of the person carried with each call |
| A component uses a model for one step, with a bounded input and output | Inference inside the component | Role of the component, validation of the output |
| The agent decides the steps of a process without a person in the loop | Business flow | Ownership, declared tools, persisted waits, recorded decisions |

Rows overlap. An internal agent that also decides the steps of a process matches both the second and the fourth, which is why the questions are asked in order and the first yes gives the place.

1. Does the agent belong to another organization? It is an emitter.
2. Does a model do one bounded step inside a component the team already owns? It is inference inside that component.
3. Does the agent decide the steps of a process, and can its owner show every obligation of a business flow? It is a business flow.
4. In every other case, the agent is an emitter, and the entry and the flows behind it carry the obligations.

Start outside. An agent moves from emitter to business flow once its owner can show the obligations listed above.

![Choosing the place of an agent](/img/diagrams/426-choosing-the-place.drawio.png)

## What an agent never is

| Never | Why |
|---|---|
| A way around a connector | Direct access to a system by an agent breaks [A3](/principles/a-separation-of-responsibilities) like any other direct access |
| An owner | Ownership is a decision right held by people ([A4](/principles/a-separation-of-responsibilities)). An agent may prepare a decision of its owner, and the owner signs it |
| An undeclared component | An agent that is deployed, holds accesses and triggers processing is declared in the catalog like any component ([F1](/principles/f-governance)) |
| A synchronous orchestrator of several domains | An agent that drives the flows of five domains in one conversation recreates the orchestration across domains the model avoids. See [Q10](/model/limits-and-open-questions) |
| A translator without validation | Output of a model enters the estate only after it has passed the schema of the published language |

![What an agent never is](/img/diagrams/427-what-an-agent-never-is.drawio.png)

## Where the model holds and where it is strained

Nobody designed the structure of the model with agents in mind, and most of it applies to them unchanged. An agent is a caller that is harder to predict, and the model was built for callers nobody controls. [The principles applied to AI agents](/ai-and-agents/principles-applied-to-ai-agents) gives the full reading; in summary:

| Family | Assessment |
|---|---|
| A · Separation of responsibilities | Holds. A3 and A4 become more important; A1 needs a precise reading when a model translates |
| B · Contracts and data | Holds, with a new demand. An agent reads the description of a contract to decide how to use it, so the meaning of a contract matters as much as its form ([Q9](/model/limits-and-open-questions)) |
| C · Circulation | Holds. C1 is what keeps an agent from reaching systems; C2 moves slow inference off the synchronous path |
| D · Triggering | Holds. An agent is a new source of requests, with volumes to declare |
| E · Reliability | Strained on E1. Replay of a processing that contains inference needs a rule the model did not state ([Q11](/model/limits-and-open-questions)) |
| F · Governance | Holds, and gains weight. A catalog that machines can read is what lets an agent find an operation without being granted it |

Four questions are open and recorded with the others. They concern agents that orchestrate across domains (Q10), replay with inference (Q11), delegated identity (Q12), and whether a model service is a system in the sense of the model (Q13).

![Where the model holds for agents, family by family](/img/diagrams/428-families-assessment.drawio.png)

## A model that agents can read

Agents read this model too. Architects already ask an assistant whether a design conforms, and coding agents write the routes that will be reviewed. RMIA is published with that in mind. Every principle has a stable identifier (A1, E5), every page exists as Markdown, and the site offers `/llms.txt` as an index and `/llms-full.txt` as a single file, as [writing and diagram style](/contributing/writing-and-diagram-style) describes.

Inside an organization that applies the model, the same holds. When components, contracts, triggers and accesses are declared as data in the catalog ([F1](/principles/f-governance)) and its rules are executable ([F2](/principles/f-governance)), an agent can query it and a pipeline can enforce it. An estate documented in slides offers neither.

![In a catalog declared as data, an agent can find and an owner still grants](/img/diagrams/429-catalog-read-by-agents.drawio.png)

## See also

- [The principles applied to AI agents](/ai-and-agents/principles-applied-to-ai-agents)
- [Agent tool access through an entry](/ai-and-agents/agent-tool-access-through-an-entry)
- [Model inference inside a component](/ai-and-agents/model-inference-inside-a-component)
- [Limits, trade-offs and open questions](/model/limits-and-open-questions)
