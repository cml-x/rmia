---
title: Model Inference Inside a Component
sidebar_position: 4
description: "Rules for calling a language model inside an entry, a business flow or a connector, with validated output, recorded decisions, replay and versions."
keywords: ["AI agents", "agentic integration", "integration architecture", "tool access for agents", "LLM in integration", "Model Context Protocol"]
image: /img/previews/ai-and-agents.png
---

Inside a component it already owns, a team adds a call to a language model. An entry reads orders that arrive as free text; a business flow sorts claims. The component keeps its role, and its consumers see the contract they had before. What follows are the rules that keep such a component conformant, role by role, then those every role shares.

![An entry extracts with a model and validates the output; a flow decides with a model, records the decision and reuses it at replay](/img/diagrams/52-inference-inside-a-component.drawio.png)

## What inference changes inside a component

Code that translates a format gives the same output for the same input and fails on what it does not understand. A model always answers. Tomorrow, it may answer differently. Three habits of integration stop being automatic as a result.

| Habit | With ordinary code | With inference |
|---|---|---|
| An invalid input is rejected | The parser fails | The model produces a plausible output from a broken input |
| A replay gives the same result | Same code, same input | Another call may give another output |
| Behavior changes only when the code changes | A release is the unit of change | A new model version changes behavior with no release of the component |

Each rule below restores one of them.

![On a broken input, code fails and a model answers anyway](/img/diagrams/441-inference-broken-input.drawio.png)

## Extraction without decision in an entry

Turning an unstructured input into the published language is translation, so it is the job of an entry, and a model may do it for an order sent by e-mail, a scanned delivery note or a claim typed in free text.

1. **The output passes a schema.** The model fills the structure of the published language, and the entry validates it like any other input, on types, allowed values and references that must exist.
2. **A doubt is a rejection.** When the model cannot find a required field, or returns a low confidence, the entry rejects the item with a reason and a recipient ([E2](/principles/e-reliability)). It does not complete the field with a likely value, because choosing a value is a decision ([A1](/principles/a-separation-of-responsibilities)).
3. **The original is kept.** The document is stored aside, and the message carries its reference and its fingerprint ([C4](/principles/c-circulation)). A person who handles a rejection sees what the model saw.
4. **The extraction is recorded.** The entry stores the output of the model with the fingerprint of the input. A replay of the same document reuses that output ([E1](/principles/e-reliability)).

Where does translation stop? Take an order by e-mail that asks for "the usual quantity". Reading "12 boxes" in a table is translation. Deciding that "the usual quantity" means the quantity of the last order is a business rule, so the entry passes the line on as undetermined and the business flow applies the rule, or asks. That line is the boundary of A1.

![Reading a value is translation; choosing one is a decision](/img/diagrams/442-inference-usual-quantity.drawio.png)

## A recorded decision in a business flow

Deciding belongs to a flow, and a flow may use a model for it, when classifying a claim, proposing a carrier or judging whether two customer records describe the same company. Such a decision is held to the standard of any business rule.

1. **The outcomes are listed.** The contract of the step states the allowed outcomes, such as "refund", "replace", "send to a person". An output outside the list is an error.
2. **The decision is a fact.** The flow records each decision with its inputs, the model version and the outcome, and publishes it when other components need it. Later steps read the recorded decision and never ask the model again.
3. **The instructions belong to the business.** The prompt and the examples say how the organization wants claims classified. By the heuristic of A1, a person from the business may want to change them, so they are business rules, versioned, owned and reviewed like the rules written in code.
4. **A person can be the next step.** For outcomes above a threshold of amount or of doubt, the flow records a wait for a person, with an owner and a deadline ([E5](/principles/e-reliability)).
5. **Decisions are sampled.** A share of the decisions is compared with what a person would decide, and the gap is followed like the gap of a reconciliation ([E6](/principles/e-reliability)).

## Rare use in a connector

Between the published language and the format of one system, both structured, inference has little to offer. A connector accepts it in one narrow case (a free-text field that the system imposes), under the same rules as an entry. It never asks a model whether to retry, which object to update, or how to repair a refused write.

![In a connector, one narrow use and three things never](/img/diagrams/443-inference-in-a-connector.drawio.png)

## Rules common to all roles

### Replay reuses the recorded output

Every processing can be replayed ([E1](/principles/e-reliability)). With inference inside, replay means running the code again on the recorded output of the model. Asking the model again would be a new decision (a different act, with its own trigger and its own trace). The record lives as long as the processing may be replayed.

![A replay reuses the record; a new decision is another act](/img/diagrams/444-inference-replay-or-new-decision.drawio.png)

### A model version is part of the contract

Schemas can stay identical while a new model version changes what a component does; [Q9](/model/limits-and-open-questions) calls this a change of meaning without a change of form. So the version is pinned and declared in the catalog. Changing it is a release, like a change of code.

An evaluation set plays the part of the contract test. It holds inputs with their expected outputs, drawn from real cases and from past errors. It runs before every change of model version, of prompt or of examples, and the owner of the component sets the result required to release.

![A change of model version is released like a change of code](/img/diagrams/445-inference-version-change.drawio.png)

### The model service is a declared access

Each call to a model operated by a provider crosses the network, and data of the estate leaves with it. The access is therefore declared in the catalog with an owner, a quota and the classes of data allowed to leave ([F1](/principles/f-governance)). Is that service a system in the sense of the model, to be reached through a connector? [Q13](/model/limits-and-open-questions) leaves the question open. For now it counts as a technical resource of the component, like a database, as long as it is master of no business data.

![The model service is an access declared in the catalog](/img/diagrams/446-inference-declared-access.drawio.png)

### Inference stays off the synchronous path when it can

Inference takes anything from a fraction of a second to tens of seconds, and nobody can say in advance which. If the caller can go on without the answer, the work travels as an event ([C2](/principles/c-circulation)). If it cannot, the decreasing timeouts of the chain include the inference, and the component settles beforehand what happens when the model is late (reject, or hand over to a person).

![Inference leaves the synchronous path when the caller can go on](/img/diagrams/447-inference-off-the-synchronous-path.drawio.png)

### Content is data

Any text a model reads may contain sentences written as instructions. The component therefore treats the model's output as untrusted input, validated by schema and bounded by the list of outcomes. What a document says grants no right; every rule that matters is enforced by code outside the model.

![What a document says grants nothing](/img/diagrams/448-inference-content-is-data.drawio.png)

## Failure modes

| What fails | What the rules do | What a reviewer checks |
|---|---|---|
| The model returns a field that is not in the document | The schema catches impossible values; sampling catches plausible ones | References are checked against real objects; the sampling rate and its gap are known |
| The model service is down | The item waits or is rejected with a reason; nothing is lost ([E3](/principles/e-reliability)) | The component has a path without inference, through a queue, a rejection or a person |
| A replay runs after a change of model version | The recorded output is reused; the result is the same as the first time | A replay test that makes no call to the model |
| The provider retires the pinned version | The change is planned like a system upgrade | The catalog gives the end date of each pinned version |
| The cost of inference grows with volume | The quota of the access limits it; declared volumes make the excess visible | A quota exists, and an alert precedes it |
| A document contains instructions | The output still passes the schema and the list of outcomes | A test with such a document, kept in the evaluation set |

## How to verify

- The output of each inference has a schema, and rejected outputs are counted.
- No adapter completes a missing field with a value chosen by the model.
- The prompt, the examples and the model version of each component are versioned and have an owner.
- The evaluation set ran at the last change, and its result is recorded.
- A replay of a processed item makes no call to the model.
- The access to the model service is declared, with its quota and the classes of data it may receive.

## See also

- [Where AI agents fit in the integration model](/ai-and-agents/where-ai-agents-fit)
- [The principles applied to AI agents](/ai-and-agents/principles-applied-to-ai-agents)
- [A · Separation of responsibilities](/principles/a-separation-of-responsibilities)
- [E · Reliability](/principles/e-reliability)
