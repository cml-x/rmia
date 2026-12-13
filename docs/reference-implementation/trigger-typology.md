---
title: Trigger Typology and Single Execution
sidebar_position: 3
description: "Requests, files, schedules, events and data changes implemented with Apache Camel and Kubernetes, run once, and watched for absence."
keywords: ["Apache Camel", "Apache Kafka", "Kubernetes", "service mesh", "API gateway", "GitOps"]
image: /img/previews/reference-implementation.png
---

The model distinguishes five triggers and assigns each one to a role ([D1](/principles/d-triggering)). This page gives, for each trigger, how the reference implementation realizes it with Apache Camel and Kubernetes, how it guarantees a single execution whatever the number of instances ([D4](/principles/d-triggering)), and how the absence of the trigger is detected ([D3](/principles/d-triggering)).

![Five triggers with their owner, single execution and absence watch](/img/diagrams/31-trigger-typology.drawio.png)

## The five triggers

| Trigger | Owner | Camel implementation | Single execution | Absence watch |
|---|---|---|---|---|
| Request | Entry | `platform-http` or the REST DSL, exposed through the API gateway | Natural, since one replica handles each request | Traffic far below its usual level |
| File | Entry | `sftp`, `file` or object-storage components, or a dedicated Kamelet | Single consumer (Camel `master` component) and a shared idempotent registry | Expected file missing at its deadline |
| Time | Business flow | `cron` or `quartz` behind the `master` component, or a Kubernetes CronJob | Leader election through a Kubernetes lease, or a CronJob with `concurrencyPolicy: Forbid` | Run not started or not finished in its window |
| Event | Subscribing business flow | `kafka` component with a named consumer group | Guaranteed by the Kafka consumer group, which gives each partition one consumer | Consumer lag above a threshold |
| Data change | Connector of the system | Debezium change capture, or polling by the connector with a persisted resume point | Single consumer and a persisted resume point | No change over a period that always has some |

## Request

A request arrives at an entry through the API gateway. Kubernetes distributes requests across the replicas of the entry, and each request is handled once by the replica that receives it. Nothing more is needed for single execution. A request retried by the caller is a second request, and idempotency ([E1](/principles/e-reliability)) handles it.

The absence of requests is less obvious to detect than the absence of a file. A web shop with no orders for an hour on a weekday afternoon is broken somewhere. The absence watch compares the traffic with its usual level for the time of day, and alerts below a threshold.

![Each request is handled by one replica](/img/diagrams/366-trigger-request.drawio.png)

## File

A file trigger is the most likely to run twice. Several replicas of an entry reading the same folder each pick up the same file; a file resent by a partner is a second copy of the same content. Two mechanisms combine:

- The Camel `master` component lets only one replica consume the folder at a time. The others wait and take over if the active one stops.
- A shared idempotent registry records the fingerprint of each file processed. A second copy is recognized and ignored, even if it arrives days later.

The entry reads a file only once it is complete. It waits for the marker file agreed with the partner, or uses a read lock. The absence watch alerts when no file has arrived by the deadline declared for the partner.

![A file trigger has one reader at a time and a registry of fingerprints](/img/diagrams/367-trigger-file.drawio.png)

## Time

A business schedule belongs to the business flow ([D1](/principles/d-triggering)). Two implementations are used, depending on how the processing runs:

- Inside a long-running flow application, a `cron` or `quartz` route sits behind the `master` component. Kubernetes leases elect one replica as leader, and only the leader fires the schedule.
- For a processing that runs and stops, a Kubernetes CronJob with `concurrencyPolicy: Forbid` starts one pod per schedule and never starts a second one while the first is running.

The cron expression and its time zone are parameters declared in Git, never constants in the route ([D2](/principles/d-triggering)). The absence watch alerts when the run has not started a few minutes after its time, and when it has not finished by the end of its window.

![A time trigger is fired by the leader, or by a job that forbids overlap](/img/diagrams/368-trigger-time.drawio.png)

## Event

An event published on Kafka is consumed by a business flow through a named consumer group. Kafka assigns each partition to one consumer of the group, so each event is processed by one replica. Events with the same key (an item code, a customer number) land in the same partition and are processed in order.

Consumer groups are named `<application>.<purpose>`, for example `catalog-flow.items`, so that the list of groups on a topic says who reads it. The absence watch is the consumer lag, and when a group falls behind beyond a threshold its owner is alerted.

![An event trigger gives each partition one consumer of the group](/img/diagrams/369-trigger-event.drawio.png)

## Data change

A change in a system belongs to its connector. Two implementations exist:

- Change capture with Debezium reads the transaction log of the system's database and turns each change into an event. It sees every change, in order, without load on the tables.
- Polling by the connector queries the system at intervals for what changed since a resume point, which it persists. It works when the log is not accessible, at the cost of a delay and some load.

In both cases one consumer reads the changes, and the resume point is persisted so that a restart neither loses nor repeats changes. The connector does not republish changes it wrote itself ([C5](/principles/c-circulation)). The absence watch alerts when no change has been seen over a period during which there always are some.

![A data change trigger has one reader of the changes and a resume point](/img/diagrams/370-trigger-data-change.drawio.png)

## Common governance controls

- Each trigger appears in the catalog with its type, its owner, its expected frequency or window and its volume.
- Schedules are parameters declared in Git, with their time zone.
- A Kyverno or OPA policy refuses a deployment that carries a scheduled or file trigger without the `trigger` label and a declared absence window.
- Schedules that call the ERP run in windows agreed with its owner, so that they do not overlap.

![The absence watch follows a declared deadline with an alert to the owner](/img/diagrams/371-trigger-absence-watch.drawio.png)

## Testing single execution

Single execution is tested, never assumed. Scheduled and file triggers are tested with at least three replicas. The test checks that one processing runs, that a second copy of a file is ignored, and that when the active replica is stopped another one takes over without running the processing twice. When the lease is lost halfway through a run, idempotency ([E1](/principles/e-reliability)) is what keeps the second run harmless.

![Testing single execution with three replicas](/img/diagrams/372-trigger-single-execution-test.drawio.png)

## See also

- [D · Triggering](/principles/d-triggering)
- [Scheduled run with a single execution](/patterns/scheduled-run-with-single-execution)
- [Change capture at the connector](/patterns/change-capture-at-the-connector)
- [Monthly billing close](/case-studies/monthly-billing-close)
