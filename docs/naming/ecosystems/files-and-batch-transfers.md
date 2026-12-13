---
title: "Naming File Transfers and Batch Runs"
sidebar_label: "Files and batches"
sidebar_position: 4
description: "Buckets, object keys, file names, schedules, run identifiers, manifests and archives named so that a file or a run can be traced to its chain and owner."
keywords: ["naming conventions", "integration naming", "Kafka topic naming", "Apache Camel route naming", "integration catalog", "integration architecture"]
image: /img/previews/naming.png
---

Files and batches are where an estate keeps its oldest habits. A folder called `IN`, a job called `JOB_NIGHT_03` and a bucket called `data-prod-new` each worked for the person who created it, and each becomes a riddle a few years later, when the file has to be found again or the job has to be moved. How files and schedules should behave is already settled by the patterns of the model ([File ingestion by reference](/patterns/file-ingestion-by-reference), [Scheduled run with single execution](/patterns/scheduled-run-with-single-execution)). This page names what they produce: storage, keys, files, schedules, runs and archives.

![A file is stored under a key that names its domain, its sender and its fingerprint; a run is named after its schedule and its period](/img/diagrams/522-files-overview.drawio.png)

| Element | Pattern | Example |
|---|---|---|
| Bucket or share | `<domain>-<direction>` | `sales-inbound`, `billing-outbound` |
| Object key of a received file | `<sender>/<type>/<yyyy>/<mm>/<dd>/<fingerprint>.<ext>` | `distributor/ORDERS/2026/12/04/9f86d0…a08.edi` |
| File written by the estate | `<sender>_<type>_<timestamp>_<sequence>.<ext>` | `billing_invoices_20261201T0420Z_000012.csv` |
| Manifest | `<file name>.manifest.json` | `billing_invoices_20261201T0420Z_000012.csv.manifest.json` |
| Schedule | `<domain>.<process>.<rhythm>` | `billing.close.monthly` |
| Scheduled job resource | `<component>-<process>-<rhythm>` | `billing-flow-close-monthly` |
| Run identifier | `<schedule>/<business period>` | `billing.close.monthly/2026-11` |
| Archive | prefix `archive/` in the bucket, with its retention rule | `billing-outbound/archive/` |

## Buckets, shares and drop folders

Storage that holds files between components is named after the domain that owns the files and the direction in which they travel, so `sales-inbound` holds the files received for sales and `billing-outbound` the files billing sends. The owner of the domain answers for the content and for who may read it ([A4](/principles/a-separation-of-responsibilities)), so the name tells an access request where to go.

Partner drop folders, on the other side of the entry, follow the partner layout of EDI, `/<partner>/<direction>/<type>/` ([Naming EDI and B2B exchanges](/naming/ecosystems/edi-and-b2b-exchanges)). Behind the entry, files are no longer the partner's and belong to the domain that processes them.

Why not one bucket per partner, or per flow? Because partners come and go by the hundreds and flows split and merge, while a domain changes rarely; per-partner buckets also multiply access policies and lifecycle rules that nobody reviews. Instead, the partner becomes the first segment of the key.

![Storage is named after the domain and the direction; partners and types are segments of the key](/img/diagrams/523-files-buckets.drawio.png)

## Object keys and file names

When the entry stores a received file, it stores it under a key it builds itself, `<sender>/<type>/<yyyy>/<mm>/<dd>/<fingerprint>.<ext>`. The fingerprint (a SHA-256 of the content, for instance) makes the key unique and makes a duplicate visible, since the same content lands on the same key whatever name the sender gave it. With the date segments, a lifecycle rule or an operator can work on a day at a time. Whatever name the sender used is kept as metadata of the object and in the event (`edi.orders.received` carries the reference, the fingerprint, the sender and the number of lines), where it is useful for support and harmless.

Files the estate writes for others carry a readable name, because a person on the other side will see it. The name is `<sender>_<type>_<timestamp>_<sequence>.<ext>`, with the sender as the domain or the partner code the receiver knows, the timestamp in UTC (ISO 8601 basic form), and a sequence per sender and type. `billing_invoices_20261201T0420Z_000012.csv` sorts correctly, says who sent what and when, and lets the receiver notice a gap in the sequence.

Spaces, accents and uppercase letters outside the standard type codes are left out of keys and names ([N5](/naming/naming-rules#n5--a-name-is-lowercase-ascii-and-fits-the-narrowest-platform)), because some file servers, some tools and some URL encodings treat them differently, and a file that cannot be addressed the same way everywhere gets lost between two of them.

![A received file is keyed by its fingerprint; a written file is named for the person who receives it](/img/diagrams/524-files-keys-and-names.drawio.png)

## Manifests, markers and checksums

A file that travels with a manifest gives it the file's name plus `.manifest.json`, so the receiver finds one from the other without a lookup table. The manifest carries the fingerprint, the number of records, the business period and the chain identifier. A completion marker, when the sender and the receiver agreed on one, is the file's name plus `.done`; checksums published alone take the extension of their algorithm, `.sha256`.

Suffixes are fixed for the estate, in a short list kept with the common foundation. Two teams that invent `.ok` and `.complete` for the same purpose force every receiver to know both.

![A manifest, a marker and a checksum each add a fixed suffix to the name of their file](/img/diagrams/525-files-manifests.drawio.png)

## Schedules and runs

A schedule belongs to the business flow that owns the rhythm ([D1](/principles/d-triggering)), and it is named after what the business calls it, on the pattern `<domain>.<process>.<rhythm>`, as in `billing.close.monthly` or `pricing.prices.daily`. The rhythm segment uses a fixed vocabulary (`hourly`, `daily`, `weekly`, `monthly`, or a named business event such as `month-end`); the exact expression and its time zone are declared beside it, because "the first day of the month at 2 a.m. in the time zone of the head office" can change without the schedule changing its name.

The platform resource that fires it (a Kubernetes CronJob, a scheduler entry) takes the component name followed by the process and the rhythm, `billing-flow-close-monthly`, so that it sorts with its component and fits the 63-character limit.

Each run has an identifier built from the schedule and the business period it covers. `billing.close.monthly/2026-11` is the close of November, whether it started at 02:00 on the first of December or was restarted at 03:10 after a node failure. An identifier built from the start time would give the restarted run a new name, and the idempotency of the close, which rests on knowing that both attempts are the same run, would be lost ([E1](/principles/e-reliability)). Logs, the events the run publishes (`billing.close.finished`) and the catalog's history of the chain all carry the run identifier.

![A schedule is named after the business rhythm; each run after the period it covers](/img/diagrams/526-files-schedules-and-runs.drawio.png)

## Archives and retention

Archived files stay in the bucket of their domain, under the prefix `archive/`, with the same key as before the move. A lifecycle rule on that prefix applies the retention, and the rule itself is named after the obligation it applies (`invoices-legal-retention`), with the duration and its legal basis recorded in the catalog. Retention periods differ by country and by document type; putting a duration in a bucket name (`archive-10y`) would make the name wrong the day the rule changes.

![Archives keep their key under an archive prefix, with a retention rule named after its obligation](/img/diagrams/527-files-archives.drawio.png)

## Regions, subsidiaries and data residency

Here the platform imposes a name more often than elsewhere. Bucket names in the large object stores are global, so two regions cannot both own a bucket called `sales-inbound`. Regional buckets kept apart for data residency therefore need a qualifier, and a prefix of the organisation is usually required as well, which gives `<org>-sales-inbound-eu` and `<org>-sales-inbound-us`. The rule of [N2](/naming/naming-rules#n2--the-scope-is-a-domain-a-system-or-a-channel) still holds for everything inside. Keys, file names, schedules and run identifiers are identical in every region, so the same flow reads and writes the same keys wherever it runs.

A subsidiary with its own process gets its own schedule and run identifiers through its domain code (`billing-fr.close.monthly`) when its close differs, for example a different calendar or a local legal step. A subsidiary that only appears as a company in a shared close stays a field of the run's data.

| Situation | Names | Where the region or entity is |
|---|---|---|
| Regional buckets for data residency | `<org>-sales-inbound-eu`, `<org>-sales-inbound-us` | Bucket suffix, required by the platform |
| Same flow in each region | same keys, same schedule names | Deployment and bucket configuration |
| Subsidiary with its own close | `billing-fr.close.monthly/2026-11` | Domain code |
| Subsidiaries in one shared close | `billing.close.monthly/2026-11` | Company field in the run's records |

![Bucket names take the region because the platform demands it; everything inside stays the same](/img/diagrams/528-files-regional-buckets.drawio.png)

## Names that point to a problem

| Name seen | What it usually means | What to do |
|---|---|---|
| `IN`, `OUT`, `TMP` at the root of a share | Nobody owns the files | `<domain>-<direction>` storage owned by a domain |
| `data-prod-new` | Environment and age in a name | Domain and direction; the environment belongs to the account or cluster |
| `JOB_NIGHT_03` | A job named after its time slot | `<component>-<process>-<rhythm>` |
| Run identified by its start time | A restart becomes another run | `<schedule>/<business period>` |
| `archive-10y` | A retention period frozen in a name | `archive/` prefix and a named retention rule |
| `.ok`, `.done`, `.complete` side by side | Each team invented its marker | One suffix per purpose, kept with the foundation |

## See also

- [File ingestion by reference](/patterns/file-ingestion-by-reference)
- [Scheduled run with single execution](/patterns/scheduled-run-with-single-execution)
- [Monthly billing close](/case-studies/monthly-billing-close)
- [Naming EDI and B2B exchanges](/naming/ecosystems/edi-and-b2b-exchanges)
