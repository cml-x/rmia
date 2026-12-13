---
title: Conformance Checklist of an Integration Chain
sidebar_position: 9
description: "Seventeen checks to review an integration chain before production, each with its principles, how to answer it and the evidence expected."
keywords: ["integration architecture", "layered integration model", "entries", "business flows", "connectors", "event bus"]
image: /img/previews/model.png
---

An integration chain conforms to the model when each question below can be answered yes, or when the matching derogation can be shown. The list serves as a review grid before production.

Each question names the principles it checks, their level, how to answer it and the evidence a reviewer expects. Most answers come from the catalog and from automatic checks; the review keeps the questions that need judgment.

![Before production, a declared chain passes the automatic checks, then the review of the questions that need judgment; derogations are recorded; after production, the observed map is compared with the declared one](/img/diagrams/09-conformance-review.drawio.png)

## When to use it

![Four moments for a review, each with its scope](/img/diagrams/218-when-to-review.drawio.png)

| Moment | Scope | Who |
|---|---|---|
| Before the first production of a chain | Every question | The owners of the components, with a reviewer from outside the team |
| At a breaking change of a contract, or a new trigger | The questions on the parts that change | The owner of the changed component |
| At the review date of a derogation | The question the derogation covers | The design authority |
| Periodically, for chains of the highest criticality class | Questions 15 to 17, against the observed map | The owner of the chain |

## A · Separation of responsibilities

| # | Question | Principles | Level | How to answer | Evidence |
|---|---|---|---|---|---|
| 1 | Is each external format translated in one place, and does no business flow know an external format? | [A1, A2](/principles/a-separation-of-responsibilities) | must | List the formats the chain reads or writes; find the single component that translates each one. Read the schemas a flow consumes | Catalog entry per format with one translator; flow schemas all in published languages |
| 2 | Is each object of a system used reached through its connector, and through it alone? | [A3](/principles/a-separation-of-responsibilities) | must | For each system object the chain touches, find its connector; check that no other path exists | Catalog link from object to connector; network and account rules on the side of the system |
| 3 | Do each component, contract, trigger and access have a named owner? | [A4](/principles/a-separation-of-responsibilities) | must | Read the catalog entries of the chain | No empty owner field |

## B · Contracts and data

| # | Question | Principles | Level | How to answer | Evidence |
|---|---|---|---|---|---|
| 4 | Do components depend only on published, versioned contracts? | [B1, B3](/principles/b-contracts-and-data) | must | Check that every call and every subscription targets a published version; look for reads of another component's storage | Declared accesses by contract version; contract tests of each consumer in the provider's pipeline |
| 5 | Do messages use the published language of an identified domain? | [B2](/principles/b-contracts-and-data) | should | Check that each schema has an owning domain; where a flow reads another domain's language, find its explicit translation | Schema registry entries with their domain |
| 6 | Does each piece of data have a master system, and are copies only derived? | [B4](/principles/b-contracts-and-data) | must | For each local copy, find its source stream and check that nothing else writes to it | One producer per stream; no write path into a copy outside its feed |

## C · Circulation

| # | Question | Principles | Level | How to answer | Evidence |
|---|---|---|---|---|---|
| 7 | Do all synchronous calls follow the direction entry → flow → connector → system? | [C1](/principles/c-circulation) | must | Draw the declared synchronous calls of the chain | Declared calls only on allowed arcs; observed calls show no other |
| 8 | Is each synchronous call justified, and does reference data circulate as complete events? | [C2, C3](/principles/c-circulation) | should | For each synchronous call, ask whether the caller can go on without the answer; review event schemas for complete state | Justification recorded per synchronous dependency; event schemas carrying the state of the object |
| 9 | Do large batches travel by reference? | [C4](/principles/c-circulation) | must | Find every file or extraction of the chain and how it is carried | Documents stored aside, events with reference and fingerprint; maximum message size enforced |
| 10 | Is an event loop impossible? | [C5](/principles/c-circulation) | must | Follow each event the chain publishes; check whether its effect can come back as the same event on the same object | Connectors skip changes they wrote; events carry the identifier of their chain |

## D · Triggering

| # | Question | Principles | Level | How to answer | Evidence |
|---|---|---|---|---|---|
| 11 | Does each trigger belong to the right role, is it declared, and is its absence monitored? | [D1, D2, D3](/principles/d-triggering) | must | List the triggers of the chain with their owners; compare with the rule of D1 | Declaration per trigger with window and time zone; an active absence alert per trigger |
| 12 | Does one trigger produce one processing, whatever the number of instances? | [D4](/principles/d-triggering) | must | Ask how single execution is guaranteed for each scheduled or file trigger | A test run with several instances, showing one processing |

## E · Reliability

| # | Question | Principles | Level | How to answer | Evidence |
|---|---|---|---|---|---|
| 13 | Can each processing be replayed without duplicates, and does each batch produce a report? | [E1, E2](/principles/e-reliability) | must | Find the idempotency key of each write; check what a batch publishes at the end | A full replay test before production; a batch report with received, processed and rejected counts |
| 14 | Does every failure end in an observable, replayable state, handled by the role that understands it? | [E3, E4](/principles/e-reliability) | must | Read the error policy of each component's contract; count the levels of retries on each path | Supervised error queues; a failure test showing the message arrives there; retries at one level |
| 15 | Does each wait have a deadline, and each critical copy a reconciliation? | [E5, E6](/principles/e-reliability) | must, should | List the waits of the chain and the copies it relies on | Inventory of open waits with their age; reconciliation with a threshold per critical copy |

## F · Governance

| # | Question | Principles | Level | How to answer | Evidence |
|---|---|---|---|---|---|
| 16 | Is the chain declared, traceable end to end and visible in the observed map? | [F1, F3, F4](/principles/f-governance) | must, must, should | Follow one test message from the trigger to the effect through its correlation identifier; look for the chain in the observed map | Catalog entries for every element; a trace of the whole chain; no gap between declared and observed exchanges |
| 17 | Is every departure from a **must** principle covered by a written, dated derogation? | [F6](/principles/f-governance) | must | List the questions above answered no for a **must** principle | A derogation per departure, approved, with a review date |

[F2](/principles/f-governance) and [F5](/principles/f-governance) concern the implementation as a whole rather than one chain. They are checked once, on the [mapping table](/reference-implementation/principle-to-mechanism-mapping) of the implementation.

## Recording the result

![A chain conforms or it does not, principle by principle](/img/diagrams/157-conforms-or-not.drawio.png)

Each question ends in one of three results.

| Result | Meaning | What follows |
|---|---|---|
| Conforms | The answer is yes, with its evidence | Nothing |
| Derogation | The answer is no for a **must** principle, and a derogation covers it | The derogation is checked for its reason, its approval and its review date |
| Nonconformity | The answer is no for a **must** principle without derogation, or a **should** principle is departed from without a recorded justification | The chain does not go to production until the gap is closed or a derogation is approved |

The review record keeps the date, the reviewer, the version of each contract reviewed and the result of each question. A later review of the same chain starts from it and looks only at what changed.

## An example of a review

The table below is illustrative. It shows the result of a review of the EDI order chain of the [case study](/case-studies/edi-orders-from-a-distributor) before its first production.

| # | Result | Note |
|---|---|---|
| 1 | Conforms | The EDI format is translated in `edi-gateway` only; the flow reads Orders of the sales domain |
| 9 | Conforms | The file is stored, the event carries its reference and fingerprint |
| 11 | Nonconformity, then conforms | The absence alert at 10:00 was missing; it was declared before production |
| 12 | Conforms | Tested with three instances, one processing per file |
| 15 | Conforms | The wait for the acknowledgment has a deadline of two hours and an alert |

## Using the checklist

![A question a tool can answer is answered by the tool](/img/diagrams/219-who-answers-a-question.drawio.png)

The checklist does not replace the automatic checks of [F2](/principles/f-governance). A question that a tool can answer should be answered by the tool, and the review keeps the questions that need judgment, such as the boundary between a business rule and a technical one.

Over time, the share of questions answered by tools should grow. The [mapping table](/reference-implementation/principle-to-mechanism-mapping) of the reference implementation shows, for each principle, whether its check is automatic, done in review or observed in production.

## See also

- [Component boundaries per role](/model/component-boundaries)
- [Principle-to-mechanism mapping table](/reference-implementation/principle-to-mechanism-mapping)
- [F · Governance](/principles/f-governance)
