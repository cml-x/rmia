---
title: Vocabulary of the Model
sidebar_position: 3
description: "Glossary of about sixty terms of the integration model, from entry and published language to idempotency key and derogation, each with what it is confused with."
keywords: ["integration architecture", "layered integration model", "entries", "business flows", "connectors", "event bus"]
image: /img/previews/model.png
---

This page is the glossary of RMIA. The terms below have a precise meaning throughout the model. A term used in another sense is an error to report. Each definition says what the term covers; the third column names the term it is most often confused with, so that a reader can tell them apart.

Terms are grouped by subject. Within a group, they appear in the order in which a reader meets them.

![The seven groups of terms and how they relate](/img/diagrams/160-vocabulary-map.drawio.png)

## Actors and scopes

![Who sends, who decides, who holds the data](/img/diagrams/161-actors-and-scopes.drawio.png)

| Term | Definition | Not to be confused with |
|---|---|---|
| **System** | An application that holds its own data and business rules (ERP, WMS, CRM). An external partner is treated as a system. | A component, which integrates where a system is integrated |
| **Core system** | A system whose failure or overload stops the business, and which the model protects first, usually the ERP, sometimes the WMS or the billing system | A master system, since a system can be master of a piece of data without being core |
| **Master system** | The system that is authoritative for a given piece of data. Each piece of data has exactly one master system. | The system that holds the most copies of the data |
| **Emitter** | Anyone who sends something into the estate without being integrated as a system on that path, for example a partner who drops files, a web shop, a mobile application | A system reached through a connector. A partner who both sends and receives is an emitter for one direction and a system for the other |
| **Domain** | A coherent business scope (sales, logistics, finance), with its own vocabulary, its own processes and an owner. | A department of the organization chart, or a system |
| **Owner** | A named team that decides how an element (component, contract, trigger, access) evolves, and answers for it. | A consumer, who is consulted and does not decide |
| **Business owner** | The person in a domain who decides on the rules of a process and receives business alerts, such as the absence of an expected file | The technical owner, who answers for the component that runs the process |
| **Design authority** | The small group that decides what cannot be automated, namely a new system, a change to a published language or a derogation ([F2](/principles/f-governance)) | A review board that approves every change |

## Components

![Components, adapters and the integration chain](/img/diagrams/162-components.drawio.png)

| Term | Definition | Not to be confused with |
|---|---|---|
| **Entry** | A component that receives what an external emitter sends and translates it into the published language of a domain. It makes no business decision. | An API gateway, which routes and protects traffic without translating formats |
| **Business flow** | A component that carries the logic of a business process of a domain. It handles published languages only, never an external format. | An integration chain, which may cross several components |
| **Connector** | A component that gives access to a coherent set of objects of a system. It translates between the published language and the format of the system, and publishes the changes of the system. It makes no business decision. | A technical driver or client library, which knows a protocol and nothing of the objects |
| **Adapter** | The generic term for entries and connectors, the two roles that translate formats. | A business flow, which translates only between published languages |
| **Event bus** | A durable, asynchronous transport that decouples those who publish from those who subscribe. | A fourth layer, because the bus holds no logic and has no role |
| **Integration chain** | The whole sequence, from the initial trigger to the final effect, which may cross several components. | A business flow, which is one component |
| **Profile** | The configuration of one emitter inside an entry shared by several emitters of the same standard, made of its identifier, its options and its expected window | A new entry, whereas a profile adds an emitter without code |
| **Quota** | The share of the capacity of a system granted to one consumer of its connector, set by the owner of the system | A rate limit applied at the border to emitters |

## Contracts and data

![A contract between a provider and its consumers; a copy derived from its master](/img/diagrams/163-contracts-and-data.drawio.png)

| Term | Definition | Not to be confused with |
|---|---|---|
| **Published language** | The contractual representation of the objects of a domain (Order, Item), used between components. The "common model" is the set of the published languages of the domains. | An enterprise-wide canonical model, shared by every domain |
| **Contract** | A versioned description of what a component offers in operations, events, schemas and service level. It is the only commitment components can hold each other to. | The documentation of an implementation, which may change without notice |
| **Compatible change** | A change to a contract that no existing consumer can notice, such as an optional field, a new operation, a new event | A change that passes the schema check but changes a meaning ([Q9](/model/limits-and-open-questions)) |
| **Breaking change** | A change that at least one consumer can notice, such as a field removed or renamed, a constraint tightened, a meaning changed. It creates a new major version. | A change of the inside of a component, which is invisible behind its contract |
| **Contract test** | A test written from the expectations of one consumer and run at each change of the provider. A change that breaks one is breaking by definition. | A test of the provider written by its own team, which checks what it does and says nothing of what others need |
| **Local copy** | A projection of master data, kept by a component from events. It is derived, so it is never modified locally and never republished as the truth. | A cache with a lifetime, which is refilled by calling the source |
| **Service level** | The commitments of a contract on availability, delay, volume and support hours | The criticality class, which sets how fast incidents are handled |

## Triggering and messages

![Three kinds of message](/img/diagrams/164-command-event-document.drawio.png)

| Term | Definition | Not to be confused with |
|---|---|---|
| **Trigger** | What starts a processing. The five types are request, file, time, event and data change. | The technical means of detecting it, such as polling a folder |
| **Business schedule** | A trigger of the type time that expresses a business calendar, such as the monthly close. It belongs to the business flow. | A technical polling frequency, which belongs to the role that acquires |
| **Data change** | A trigger born inside a system when one of its objects changes, a creation or a deletion included. It belongs to the connector of that system. | An event, which is the published form of the change |
| **Command** | A message that expresses an intention ("do this"), sent to a single recipient. | An event, which records what happened while a command can be refused |
| **Event** | A message that expresses a fact that happened ("this occurred"), meant for subscribers the emitter does not know. | A notification that only names the object and sends every subscriber back to the source ([C3](/principles/c-circulation)) |
| **Document** | A batch of data (a file, an extraction) carried by reference, the message holding only its location and its fingerprint. | A message whose content is the data itself |
| **Fingerprint** | A hash of the content of a document, used to detect a duplicate and to check integrity | The name of the file, which a partner may reuse for different content |
| **Wait** | The persisted state of a processing suspended until a fact or a date, such as an acknowledgment or an effective date. | A blocked thread or a timer in memory, which is lost when the component restarts |
| **Deadline** | The date or delay after which a wait or an expected trigger is overdue, with the action planned when it passes | A timeout on a call |
| **Window** | The period in which a trigger is expected or allowed, with its time zone, for example before 10:00 on working days | A deadline, which only expires, whereas a window opens and closes |

## Reliability

![From a failure to a replay without a duplicate](/img/diagrams/165-reliability-terms.drawio.png)

| Term | Definition | Not to be confused with |
|---|---|---|
| **Idempotency key** | A business identifier carried by a message, such as an order number or a customer and a period, that lets the receiver recognize a message it has already processed | A technical message identifier, which changes when the message is sent again |
| **Replay** | Processing a message or a batch again after an incident, without producing a duplicate effect ([E1](/principles/e-reliability)) | A retry, which repeats a call that has just failed |
| **Retry** | A technical repetition of a failed call, done at one level only, usually in the connector ([E4](/principles/e-reliability)) | A compensation, which undoes steps already done |
| **Compensation** | The business action that undoes a step already done when a later step of the process fails, decided by the business flow | A rollback inside one system, which a transaction handles |
| **Error queue** | The place where a message that failed waits, observable and replayable, with an alert to the owner ([E3](/principles/e-reliability)) | A log, where a failed message is written and forgotten |
| **Batch report** | The account of a batch: received, processed, rejected, with the reason of each rejection ([E2](/principles/e-reliability)) | A success or failure status for the whole batch |
| **Absence alert** | An alert raised when an expected trigger has not arrived by its deadline ([D3](/principles/d-triggering)) | An error alert, which needs something to have happened |
| **Single execution** | The guarantee that one trigger produces one processing whatever the number of instances of the component ([D4](/principles/d-triggering)) | Running the component on one instance only |
| **Reconciliation** | A periodic comparison of a master system with its copies, with an alert above a threshold ([E6](/principles/e-reliability)) | A replay, which repairs what reconciliation finds |

## Coordination

![Orchestration inside a domain, choreography between domains](/img/diagrams/166-orchestration-and-choreography.drawio.png)

| Term | Definition | Not to be confused with |
|---|---|---|
| **Orchestration** | One business flow that drives the steps of a process inside a domain and knows their order | Choreography |
| **Choreography** | Flows of several domains that answer each other's events, without one of them driving the whole | A chain without an owner, as each flow keeps its owner and the chain stays visible through its identifier |
| **Correlation identifier** | The identifier of the integration chain, created at the trigger and carried by every message it causes ([F3](/principles/f-governance)) | The idempotency key, which identifies a business object |
| **Resume point** | The position from which a connector that polls a system starts again after a stop, so that no change is lost or read twice | A timestamp of the last run, which misses changes made during the run |

## Governance

![The declared map compared with the observed map](/img/diagrams/167-governance-terms.drawio.png)

| Term | Definition | Not to be confused with |
|---|---|---|
| **Catalog** | The versioned register of components, contracts, triggers, accesses and their owners. What it does not hold does not exist ([F1](/principles/f-governance)). | A wiki page describing the estate |
| **Access** | The right of one component to call an operation or read a stream of another, declared in the catalog and approved by its owner | A network route, which is one of the means that enforce an access |
| **Declared map** | The exchanges between components as the catalog describes them | The observed map, built from what actually happens |
| **Observed map** | The exchanges between components as calls, traces and reads show them ([F4](/principles/f-governance)) | Monitoring dashboards, which show health without showing who talks to whom |
| **Derogation** | A written, justified, approved and dated exception to a **must** principle, with a review date ([F6](/principles/f-governance)) | A known issue on a backlog |
| **Criticality class** | The level of a chain that sets how fast its incidents are handled and who is on call | The service level of a contract |
| **Mapping table** | The table of an implementation that gives, for each principle, the mechanism that realizes it ([F5](/principles/f-governance)) | A list of products |

## Terms of the pages

These words describe the model and its pages. They are not on the map above.

| Term | Definition | Not to be confused with |
|---|---|---|
| **Principle** | A rule of the model with a stable identifier (A1, C2) and a level, **must** or **should** | A pattern, which applies several principles to a recurring situation |
| **Pattern** | A generic answer to a recurring integration situation, stated with its context, its forces, its solution and the principles it applies | A template, which is code ready to run |
| **Forces** | The constraints of a situation that pull in different directions and that the solution of a pattern has to balance, such as a caller who waits and a slow system | The requirements of one project |
| **Conformance** | The state of a chain for which each question of the [conformance checklist](/model/conformance-checklist) is answered yes, or covered by a derogation. It is assessed principle by principle | A maturity level, which the model does not have |
| **Realization** | The mechanism by which an implementation satisfies a principle, recorded in its mapping table ([F5](/principles/f-governance)) | The principle itself, which names no product |
| **Implementation** | A set of products and practices that realizes the model as a whole. The [reference implementation](/reference-implementation) is one example | The model, which prescribes none |

## Normative terms

![What follows when a principle is not followed](/img/diagrams/152-normative-terms.drawio.png)

The words **must**, **should** and **may** carry the meaning given in [scope, assumptions and normative terms](/model/scope-and-assumptions). In normative pages they are written in bold when they carry that meaning, and they are avoided otherwise.

## See also

- [Layered overview of the model](/model/layered-overview)
- [Anatomy of an integration chain](/model/integration-chain-anatomy)
- [Writing and diagram style](/contributing/writing-and-diagram-style)
