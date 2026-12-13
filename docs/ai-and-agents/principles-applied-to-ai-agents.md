---
title: The Principles Applied to AI Agents
sidebar_position: 2
description: "The 29 integration principles read for AI agents and model inference, showing which hold as written and which need a reading, with seven extra checks."
keywords: ["AI agents", "agentic integration", "integration architecture", "tool access for agents", "LLM in integration", "Model Context Protocol"]
image: /img/previews/ai-and-agents.png
---

This page reads each of the twenty-nine principles for a chain that involves an AI agent or model inference. For each principle it gives the reading and a status. **Holds** means the principle applies as written. **Reading** means it applies and needs the interpretation given here. **Strained** means the principle is right in intent and the model does not yet say how to satisfy it.

No principle is withdrawn or weakened for agents. A chain with an agent is reviewed with the same [conformance checklist](/model/conformance-checklist), completed by the checks at the end of this page.

![For agents, 21 of the 29 principles hold, 7 need a reading, 1 is strained](/img/diagrams/430-principles-status-for-agents.drawio.png)

## A · Separation of responsibilities

| Id | Reading for agents | Status |
|---|---|---|
| A1 | A model used in an adapter extracts and translates; it does not choose. Filling a missing field with a likely value, or picking between two readings of an ambiguous document, is a decision, so the adapter rejects or asks, and the business flow decides | Reading |
| A2 | The prompt and the examples that turn one external format into the published language live in one component. Two components that each "understand supplier invoices" with their own prompt are two translators of one format | Holds |
| A3 | An agent reaches an object of a system through its connector, by way of an entry and a flow. Generated queries against the database of a system are direct access | Holds |
| A4 | An agent has an owner, who answers for its actions and its accesses. The prompt, the tool list and the model version are owned like code. An agent is never the owner of anything | Holds |

## B · Contracts and data

| Id | Reading for agents | Status |
|---|---|---|
| B1 | A tool offered to an agent is an operation of a published contract. The agent depends on the contract, and nothing in the description of a tool reveals the system behind it | Holds |
| B2 | Tools speak the published language of their domain. An agent that works across domains meets several languages, as a flow does, and does not get a merged model made for its convenience | Holds |
| B3 | An agent reads the description of an operation to decide how to use it. A description that changes meaning breaks agents without changing any schema, so descriptions are versioned with the contract | Reading |
| B4 | The memory of an agent and its retrieval index are local copies. They are derived from the master through its events, never modified locally, and never served to others as the truth | Reading |

## C · Circulation

| Id | Reading for agents | Status |
|---|---|---|
| C1 | An agent outside enters through an entry. An agent that holds the role of a flow calls connectors and never another flow | Holds |
| C2 | Inference is slow and its duration varies. Work that includes it leaves the synchronous path whenever the caller can go on without the answer | Holds |
| C3 | An agent that consumes events needs the complete fact. A notification sends it back to the source with a call per event, at the pace of an agent | Holds |
| C4 | Documents given to a model travel by reference, and the component that calls the model fetches them. The event never carries the document | Holds |
| C5 | An agent that reacts to an event by writing to a system can cause the same event again. Two agents that answer each other form a loop with no natural end, so every chain carries a limit of steps | Reading |

## D · Triggering

| Id | Reading for agents | Status |
|---|---|---|
| D1 | A request from an agent is an external stimulus and belongs to the entry. An agent that wakes on a business calendar holds a trigger of a business flow | Holds |
| D2 | The entry for agents declares its expected volumes and its quotas per agent identity. The declared figure is what makes a runaway agent visible | Holds |
| D3 | An agent expected to act, such as a nightly review of open claims, has a deadline and an absence alert like any trigger | Holds |
| D4 | Several instances of an agent that receive the same event produce one processing | Holds |

## E · Reliability

| Id | Reading for agents | Status |
|---|---|---|
| E1 | Writes requested by an agent carry an idempotency key derived from the business intention, so a retry in other words has no second effect. Replay of a processing that contains inference reuses the recorded output of the model and does not ask again | Strained, see [Q11](/model/limits-and-open-questions) |
| E2 | A batch handled with inference reports the items processed, rejected and left undecided. "The model was not sure" is a rejection with a reason and a recipient | Holds |
| E3 | An inference that fails, times out or returns an invalid output ends in an observable state. An agent that gives up in the middle of a task leaves a record of the steps done | Holds |
| E4 | Technical retries of a call to a model happen at one level. An agent does not retry a business refusal by rephrasing the request until it passes | Reading |
| E5 | A person who must approve an action of an agent is a wait, persisted outside the agent with an owner and a deadline | Holds |
| E6 | Decisions taken with inference are sampled and compared with the decision a person would take. The gap is measured like the gap of a copy | Reading |

## F · Governance

| Id | Reading for agents | Status |
|---|---|---|
| F1 | Agents, their tools, their model versions and their accesses are declared in the catalog. Discovering an operation in the catalog does not grant it | Holds |
| F2 | Limits on agents are executable, in the form of allowed tools, quotas, maximum steps and operations that need approval. A written policy an agent is asked to respect is not a control | Holds |
| F3 | The correlation identifier crosses the agent. Each call carries the identity of the agent and of the person it acts for, and each decision is recorded with the model version | Reading |
| F4 | The calls an agent really makes are compared with the tools declared for it. A tool granted and never used is removed | Holds |
| F5 | The model names no vendor of models and no agent protocol. Each implementation shows how its agents satisfy each principle | Holds |
| F6 | An agent that needs to bypass a principle needs a derogation approved by people. An agent never grants itself one | Holds |

## What the reading shows

Twenty-one principles hold as written and seven need a reading. Only E1 is strained, on replay.

The seven readings have three causes. A model can decide where the code around it was only meant to translate or to retry, which concerns A1, E4 and E6. It can change behavior while every schema stays the same, which concerns B3. And an agent keeps a memory and acts in long sequences, which concerns B4, C5 and F3.

The principles also show what they do not cover. Nothing in the six families states how an agent proves for whom it acts, or which data may be sent to a model operated by another organization. These are questions of security and of data protection, which the model treats today only through declared accesses. They are recorded as [Q12 and Q13](/model/limits-and-open-questions).

![Three causes behind the seven readings](/img/diagrams/431-three-causes-of-the-readings.drawio.png)

## Additional checks for a chain with an agent

These checks complete the conformance checklist when a chain involves an agent or inference. Each refers to the principle it verifies.

| # | Check | Principles | Evidence |
|---|---|---|---|
| G1 | Does the agent reach the estate only through an entry or, as a flow, only through declared connector operations? | A3, C1 | Declared accesses of the agent; observed calls show no other path |
| G2 | Does every output of a model pass a schema before it has any effect, with a rejection path for doubtful outputs? | A1, E2 | Schema of the output; count of rejections and of undecided items |
| G3 | Does every write requested by an agent carry an idempotency key derived from the intention? | E1 | Two requests in different words for the same intention produce one effect |
| G4 | Is the output of each inference recorded, with the model version, and reused at replay? | E1, F3 | A replay test that makes no call to the model |
| G5 | Are irreversible operations behind an approval that is a persisted wait? | E5 | List of operations that need approval; open approvals with their age |
| G6 | Are the tools, quotas, step limit and model version of the agent declared, and is a change of model version treated as a change of contract? | F1, F2, B3 | Catalog entry of the agent; evaluation run at the last change of version |
| G7 | Does each call carry the identity of the agent and of the person or organization it acts for? | A4, F3 | A trace that shows both identities from the entry to the system |

G2 and G4 apply to every component that calls a model, whatever its role. The other checks apply to the chain that the agent enters or carries.

![The seven additional checks, placed on a chain with an agent](/img/diagrams/432-additional-checks.drawio.png)

## See also

- [Where AI agents fit in the integration model](/ai-and-agents/where-ai-agents-fit)
- [Conformance checklist of an integration chain](/model/conformance-checklist)
- [Limits, trade-offs and open questions](/model/limits-and-open-questions)
