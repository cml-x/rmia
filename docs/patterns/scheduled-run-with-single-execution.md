---
title: Scheduled Run With a Single Execution
sidebar_position: 6
description: "Run a business schedule once whatever the number of instances, with a declared window, an absence alert and idempotent steps."
keywords: ["integration patterns", "enterprise integration patterns", "event-driven architecture", "Apache Camel"]
image: /img/previews/patterns.png
---

A processing starts at a given time, be it a monthly closing, a nightly reconciliation, the daily activation of prices or the weekly statement to a partner. The schedule belongs to the business flow, it is declared outside the code, it runs once whatever the number of instances, and its absence raises an alert. Time is a trigger like any other, and it deserves the same care as a request or an event.

![A scheduled run that is declared, executed once and watched for absence](/img/diagrams/14-scheduled-run.drawio.png)

## Context

![Without the pattern, a timer in the code runs once per instance](/img/diagrams/248-scheduled-context.drawio.png)

Scheduled processing is often the majority of the flows of an information system, and the least visible. Schedules hidden in code cannot be audited, overlap on the same system, and run several times as soon as a component is scaled out. When a schedule stops running, nothing fails. The work is simply not done, and someone notices days later.

A layered model that only knows requests coming from outside has no owner for these runs. They end up in connectors, in database jobs or on a server no one remembers, which is one of the [blind spots of a naive layered model](/model/blind-spots-of-naive-layering).

## Forces

- Whoever may change a date of closing must own the schedule, without touching a connector.
- Several instances of a component must not run the same schedule several times.
- A schedule that does not start produces no error.
- Schedules that call the same system at the same time overload it.
- Time zones and changes of daylight saving time move a run without anyone deciding it.
- A run interrupted in the middle must be resumed without doing twice what was already done.

## Solution

1. The **business flow** owns the schedule; a connector never carries a business calendar.
2. The schedule is **declared** outside the code: expression, time zone, expected window, volume, owner.
3. **One execution** is guaranteed by the platform, through leader election, a single active consumer or a scheduler that forbids concurrent runs.
4. An **absence alert** fires when the run has not started, or not finished, within its window.
5. Runs that call a core system are placed in **windows agreed** with the owner of that system, who also sets the maximum rate.
6. Each run is **idempotent**, so that a restart after an incident resumes without duplicates.

## Walking through it

![During the monthly close, one instance runs and another takes over after a failure](/img/diagrams/249-scheduled-sequence.drawio.png)

1. The declaration of `billing-flow` contains the schedule `0 2 1 * *`, the time zone of the company, the window 02:00 to 05:00, an expected volume of about 40,000 deliveries (illustrative) and the owner, the billing team.
2. Three instances of `billing-flow` are running. At 02:00, instance 1 holds the lease and starts the run; instances 2 and 3 see the lease and do nothing.
3. The run requests the extraction from `cnx-erp` ([command and event pair](/patterns/command-event-pair)), then creates the invoices at the rate set by the owner of the ERP, each with the idempotency key customer and period.
4. At 03:10, instance 1 is stopped by a node failure. Its lease expires; instance 2 takes it and resumes the run. The invoices already created are recognized by their keys and skipped.
5. At 04:20, the run publishes `billing.close.finished` with its report. The absence watch, which would have alerted at 02:15 for a run not started and at 05:00 for a run not finished, stays silent.

## Guaranteeing one execution

![Four ways to guarantee one execution, each with its limit](/img/diagrams/250-single-execution-mechanisms.drawio.png)

| Mechanism | How it works | Limit |
|---|---|---|
| Leader election by lease | Instances compete for a lease in a shared store; only the holder runs schedules | The lease duration sets how fast another instance takes over after a failure |
| Single active consumer | The schedule produces a message; only one consumer of a group receives it | The schedule itself must still run once, or produce duplicate messages that are deduplicated |
| Scheduler that forbids overlap | An external scheduler starts one job and refuses a second while the first runs | The job runs outside the component, which must expose an entry point for it |
| Lock in a database | The run takes a lock with an expiry before it starts | The lock must expire if the holder dies, or the schedule stops for good |

Whatever the mechanism, it is provided by the platform and the same for every flow. A lock coded by each team is a lock that each team will get wrong once.

## Time zones

A schedule without a time zone runs in the time zone of the server, which changes when the server moves. The time zone is declared with the expression. Runs between 02:00 and 03:00 deserve attention. On the night daylight saving time starts, that hour does not exist in many time zones, and on the night it ends, it happens twice. The declaration says what happens on those nights, and the single execution guarantee covers the second occurrence. When stores or sites span several time zones, the run is planned once per time zone, and each run carries its time zone in its report.

## Failure modes

![A run that does not start is noticed from outside the component](/img/diagrams/251-scheduled-absence.drawio.png)

| What fails | What the pattern does | What a reviewer checks |
|---|---|---|
| The component is scaled to three instances | One instance runs; the others stand by | Single execution is provided by the platform, not by the code of the flow |
| The instance that runs dies | Another takes over and resumes | The run is idempotent; the lease expires in a declared time |
| The run does not start | Alert at the end of the start tolerance | The watch is outside the component it watches |
| The run takes much longer than usual | Alert at the end of the window | The window is declared with the expected volume |
| Two schedules hit the ERP at 02:00 | The owner of the ERP sees both in the catalog and assigns windows | Each schedule that calls a core system names its window and rate |

## Principles applied

| Principle | How |
|---|---|
| [D1](/principles/d-triggering) | The business calendar belongs to the business flow |
| [D2](/principles/d-triggering) | The schedule and its time zone are declared outside the code |
| [D3](/principles/d-triggering) | A run that does not start or does not finish raises an alert |
| [D4](/principles/d-triggering) | One run per trigger, whatever the number of instances |
| [E1](/principles/e-reliability) | A restart creates no duplicate |

## Consequences

Schedules become a list that can be read, compared with the capacity of each system, and changed by their owner. An auditor can answer "what runs at night on the ERP" from the catalog. Scaling a flow no longer changes what it does.

The costs are that the platform must provide single execution and an absence watch, and that each flow must declare its schedules instead of writing one line of code. Idempotent runs require business keys on every write, which some older systems make hard.

## When not to use it

![Is a scheduled run of the business flow the right trigger?](/img/diagrams/252-scheduled-when-not.drawio.png)

- The processing reacts to something that happens, such as a file or a change. Trigger it on that event, not on a timer that checks every five minutes.
- The schedule is purely technical and has no business meaning, such as the purge of a temporary folder. It then belongs to the platform, not to a business flow, though it still deserves a declaration.

## How to verify

- Every schedule in the estate appears in the catalog with its expression, time zone, window, owner and the systems it calls.
- No connector contains a schedule with business meaning.
- A test runs the flow with three instances and checks that one run happens.
- A test stops the instance that runs and checks that the run resumes without duplicates.
- A test prevents the run from starting and checks that the alert reaches the owner.

## Related patterns

![How this pattern connects to the others](/img/diagrams/253-scheduled-related.drawio.png)

The run often starts with a [command and event pair](/patterns/command-event-pair) toward a connector, and ends by publishing an event others subscribe to. A daily activation of planned changes is shown in [ERP prices with an effective date](/case-studies/erp-prices-with-an-effective-date).

## Example

The billing close starts on the first of the month at 2 a.m. in the time zone of the company, in a window reserved with the owner of the ERP. An alert fires if it has not started at 2:15 or has not finished at 5:00. Three instances are running; one execution happens. See [monthly billing close](/case-studies/monthly-billing-close), and [trigger typology and single execution](/reference-implementation/trigger-typology) for leases and schedulers in one implementation.

## See also

- [D · Triggering](/principles/d-triggering)
- [ERP prices with an effective date](/case-studies/erp-prices-with-an-effective-date)
- [Anatomy of an integration chain](/model/integration-chain-anatomy)
