---
title: "Triggering of Integration Chains (Principles D1 to D4)"
sidebar_label: "D · Triggering"
sidebar_position: 4
description: "Principles D1 to D4 give each trigger to the role that owns the decision, declare it, alert when it does not come and guarantee one execution per trigger."
keywords: ["integration principles", "integration architecture", "integration governance", "event-driven architecture"]
image: /img/previews/principles.png
---

Four principles cover what starts a processing: who owns a trigger, where it is written down, what happens when it does not come, and how many times it runs. They answer a question that layered models usually leave aside, because they assume every processing starts with a request from outside.

![External stimuli belong to the entry, business calendars to the business flow, changes in a system to its connector](/img/diagrams/123-d-trigger-ownership.drawio.png)

| Id | Principle | Level |
|---|---|---|
| D1 | A trigger belongs to the role that carries the decision | must |
| D2 | Every trigger is declared | must |
| D3 | An absence is an event | must |
| D4 | One execution per trigger | must |

A processing starts for one of five reasons: an emitter sends something, a file is fetched from a partner, a date in the business calendar arrives, data changes in a system, or an event is published on the bus. Each of these has a natural owner and a pace, and each fails in its own way. The most dangerous failure is the quiet one, where a trigger that does not come produces no error and the chain it should have started simply does not run. The [blind spots of a naive layered model](/model/blind-spots-of-naive-layering) explain why this family exists.

## D1 · A trigger belongs to the role that carries the decision

**Level: must.** An external stimulus belongs to the entry. So does fetching a file from a partner at regular intervals, which is only the technical pace of acquisition. A business calendar belongs to the business flow. A change in a system belongs to its connector.

![The billing flow owns the schedule of the closing; the entry owns the pace at which a partner server is fetched](/img/diagrams/124-d1-who-owns-the-trigger.drawio.png)

| Trigger | Owner |
|---|---|
| A request, a message or a file sent by an emitter | The entry |
| A file fetched from a partner at regular intervals | The entry |
| A business calendar, such as a closing, a campaign or an effective date | The business flow |
| A change in a system | The connector of that system |
| An event published on the bus | The business flow that subscribes to it |

### Why

Whoever may legitimately change a trigger must own it. Finance decides the date of the monthly closing; if the schedule is coded in the ERP connector, moving the closing means asking the ERP team to change its connector, for a decision that is not theirs. A partner decides when it drops files; if a business flow polls the drop folder, the flow knows the folder, the protocol and the credentials, which belong to the entry ([A1](/principles/a-separation-of-responsibilities)).

The rule also tells where to look. When a processing starts at the wrong time, the owner of the trigger is the one to ask, and the table above says who that is.

### What it looks like

| Conforms | Does not conform |
|---|---|
| The billing flow owns the schedule "first day of the month, 2 a.m." | The schedule of the monthly closing coded in the ERP connector |
| The EDI entry polls the partner's server every fifteen minutes | A business flow that polls the drop folder of a partner itself |
| The ERP connector captures the entry of a new price | The pricing flow queries the ERP every hour to find new prices |
| The pricing flow activates prices whose effective date has come | The ERP connector publishes only "today's prices" |

### What goes wrong without it

The ERP connector holds the schedule of the monthly closing. Finance decides to close on the second working day instead of the first. The change is requested from the ERP team, which has a release freeze that month. Finance closes by hand.

### Hard cases

![A schedule the business cares about is a business calendar; any other is a technical pace of acquisition](/img/diagrams/128-d1-calendar-or-pace.drawio.png)

- Fetching a file on a schedule looks like a calendar, and it belongs to the entry anyway, because the stimulus is the partner's file, and the schedule is only how often the entry looks.
- A hosted service that pushes notifications (webhooks) is a system the organization is a customer of. Its notifications are treated as data changes and belong to its connector. [Q7](/model/limits-and-open-questions) records the debate.
- A flow that needs both a calendar and an event (activate prices at midnight, but only those entered by then) owns both triggers. They are declared separately.

### How to verify

- In the catalog, each trigger is attached to the role the table assigns to it.
- No connector holds a business schedule; no flow holds the credentials of a partner endpoint.

## D2 · Every trigger is declared

**Level: must.** Each trigger is declared outside the code, with its type, its owner, its expected frequency or window, its time zone and its volume.

![The declaration of a trigger, read by the catalog and by the absence alert](/img/diagrams/125-d2-declared-trigger.drawio.png)

### Why

A schedule buried in code is invisible. No one can see that three heavy extractions run at 2 a.m. against the same ERP, or that a closing and a backup share the same window. A declared trigger can be read by the owner of the system it calls, weighed against its capacity and planned around.

The declaration also carries what the code does not say. A cron expression without a time zone runs at the time of the server, which changes when the server moves. A file trigger without an expected volume cannot tell a normal day from an anomaly.

### What it looks like

| Declared field | Example |
|---|---|
| Type | Time |
| Owner | Billing flow, finance as business owner |
| Expected frequency or window | First day of the month, between 2 a.m. and 5 a.m. |
| Time zone | The time zone of the head office |
| Volume | Tens of thousands of delivery lines |
| Systems called | `cnx-erp`: extraction, invoice creation |

### What goes wrong without it

Two teams each schedule a heavy job against the ERP at 1 a.m., one for reporting, one for a reconciliation. Neither knows about the other. The ERP slows down every night, and its owner spends weeks finding out why.

### Hard cases

- Event triggers are declared too, with the stream, the expected rate, and what a burst looks like.
- A trigger whose frequency depends on the business (orders arrive when customers buy) is declared with a range rather than a value.
- Changing a declaration is a change like any other, which is versioned, approved by the owner and deployed with the code.

### How to verify

- No deployment without the matching declaration in the catalog.
- The schedule in the code is read from the declaration, never written as a constant.

## D3 · An absence is an event

**Level: must.** Each expected trigger has a deadline. When it has not come by that deadline, an alert goes to its business owner.

![A bell at the entry gate sets Yam walking; a second marker, with a clock, watches for the bell that does not ring](/img/illustrations/the-trigger-bell.svg)

![A closing that has not started at its deadline raises an alert to finance and to the on-call team](/img/diagrams/126-d3-absence-is-an-event.drawio.png)

### Why

A chain that never starts produces no error. Logs are empty, queues are empty, dashboards are green. The only sign is the absence of what should have happened, whether the partner's file that did not arrive, the closing that did not start, or the change capture that has been silent for a day during which there are always changes.

An absence alert turns that silence into an event. It goes to the business owner, because the business owner is the one who knows what the absence means: a partner that forgot to send, a public holiday, or a broken chain.

### What it looks like

| Trigger | Deadline | Alert to |
|---|---|---|
| Distributor's order file | No file by 10 a.m. on a working day | Sales administration |
| Monthly closing | Not started by 2:15 a.m. on the first day | Finance, billing on-call |
| Price activation | No activation by 12:15 a.m. when prices were planned | Pricing team |
| Change capture of items | No change in four working hours | ERP team |

### What goes wrong without it

A partner changes the address of its server and forgets to tell anyone. The entry finds no file and logs nothing, because finding no file is normal. Three days later, a buyer calls to ask why the orders were not delivered.

### Hard cases

- Business calendars have exceptions such as public holidays, closing days and seasonal peaks. The deadline follows the calendar the business uses, or the alert becomes noise and people ignore it.
- An event stream with irregular traffic needs a window wide enough to avoid false alerts and narrow enough to be useful.
- An absence alert that fires every day is broken. It is either fixed or removed, never left to ring.

### How to verify

- Each declared trigger has an active absence alert.
- Each absence alert has a business owner who receives it.

## D4 · One execution per trigger

**Level: must.** Whatever the number of instances of a component, one trigger produces one processing.

![Three instances receive the trigger; one takes the lease and runs the closing once](/img/diagrams/127-d4-one-execution-per-trigger.drawio.png)

### Why

Components are scaled out for availability and load. A schedule that runs in each instance runs three times when three instances are deployed; a folder read by three instances is read three times. Scaling out must not change the functional result.

Event triggers are protected by the bus, which delivers each event to one consumer of a group. Time and file triggers are not, and they need an explicit mechanism, which can be a lock, a lease, an election, or a single scheduler outside the instances.

### What it looks like

| Conforms | Does not conform |
|---|---|
| The closing takes a lease before starting; other instances skip | A closing run three times because three instances are running |
| The entry marks a file as taken before reading it | Two instances read the same file and publish the same orders |
| Replays rely on [E1](/principles/e-reliability) when a lease is lost halfway | A lost lease leaves the run half done with no way to resume |

### What goes wrong without it

The billing flow is scaled to three instances to handle the load at the end of the month. Each instance has the closing schedule. On the first of the month, three closings start; idempotency keys prevent duplicate invoices, but the ERP receives three times the expected load in its night window.

### Hard cases

- A single execution is protected, never guaranteed absolutely. A lease can expire while the holder still runs. Idempotency ([E1](/principles/e-reliability)) is what makes a rare double execution harmless.
- Some processing is meant to run in parallel, as with a batch split into parts processed by several instances. D4 then applies to the split, which happens once.

### How to verify

- Scheduled and file triggers are always tested with several instances.
- The run history shows one run per trigger.

## How the four principles work together

| Pair | Relation |
|---|---|
| D1 and D2 | D1 says who owns a trigger; D2 makes it visible to everyone else |
| D2 and D3 | A declared window is what gives D3 its deadline |
| D3 and [E3](/principles/e-reliability) | E3 makes failures visible; D3 makes absences visible |
| D4 and [E1](/principles/e-reliability) | D4 prevents most double executions; E1 makes the remaining ones harmless |
| D1 and [A1](/principles/a-separation-of-responsibilities) | A business schedule is a decision, and decisions live in the flow |

The difficulty of this family is that triggers are scattered across roles, and the people who care about them are not the people who run them. Finance cares about the closing, and the billing team runs it; sales administration cares about the partner's file, and the entry team runs it. Declarations and absence alerts are what connect the two.

## See also

- [Anatomy of an integration chain](/model/integration-chain-anatomy)
- [Scheduled run with a single execution](/patterns/scheduled-run-with-single-execution)
- [Change capture at the connector](/patterns/change-capture-at-the-connector)
- [Monthly billing close](/case-studies/monthly-billing-close)
- [Trigger typology and single execution](/reference-implementation/trigger-typology), in the reference implementation
