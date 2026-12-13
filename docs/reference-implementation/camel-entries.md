---
title: Entries With Apache Camel
sidebar_position: 9
description: "Entries with Apache Camel, with validation at the border, normalization to the published language, a correlation identifier and one channel per emitter."
keywords: ["Apache Camel", "Apache Kafka", "Kubernetes", "service mesh", "API gateway", "GitOps"]
image: /img/previews/reference-implementation.png
---

Whatever arrives from outside (a REST call, a file dropped on a server, an EDI message) comes in through an entry. Absorbing that variety of channels and formats is its whole purpose. Behind it, a business flow such as `sales-flow` only ever sees the published language of its domain.

![An entry at the border validates, normalizes and correlates](/img/diagrams/37-camel-entries.drawio.png)

## Concepts

A channel is a point of arrival dedicated to one type of consumer or partner. The entry plays the Normalizer of the integration patterns, converting several external formats into a single one. And it validates at the border, so an invalid message stops at the entry instead of travelling on.

## What an entry does

| Step | What it means |
|---|---|
| Validate | Check the structure and the mandatory fields; reject with an explicit error, to the emitter, what is invalid |
| Normalize | Convert the external format into the published language |
| Correlate | Create the correlation identifier when the emitter did not send one, and propagate it ([F3](/principles/f-governance)) |
| Hand over | Call the business flow synchronously, or publish a command or an event |

All four steps happen once, and here, so that no flow downstream ever has to cope with an invalid message, a foreign format or a missing chain identifier.

![The four steps of an entry, each done once](/img/diagrams/400-entry-four-steps.drawio.png)

## What an entry never does

Business logic stays out. "Accept the order only if the customer is not blocked" is a rule of the sales domain, so it lives in the flow; checking that the order has a delivery address is validation of the input, so it lives in the entry. Where exactly is the line? According to [A1](/principles/a-separation-of-responsibilities), anything a business person might one day want to change is a rule.

![Validation stays in the entry, the rule goes to the flow](/img/diagrams/401-entry-validation-or-rule.drawio.png)

## Rejecting at the border

Only the entry knows the emitter, and so only the entry can tell it what went wrong ([E4](/principles/e-reliability)). The web shop gets an HTTP error with the reason. A partner gets a rejection in its own format (an EDI error message, a rejection file) or a line in its batch report.

Precision matters here. With "line 14, unknown item code 99812" the partner fixes its data, whereas "invalid file" only makes it resend the same file.

![A rejection goes back in the form the emitter can use](/img/diagrams/404-entry-rejections.drawio.png)

## One channel per emitter

Every partner gets an identified channel with its own credentials and quotas. When several partners speak the same standard format, they share one translation, plus a profile per partner for its variations ([A2](/principles/a-separation-of-responsibilities)). So a new carrier with a known format costs a profile in the existing entry. A new format costs more, since it needs a new translation in the entry that owns the channel.

| Channel | Camel implementation | Exposure |
|---|---|---|
| REST from web and mobile | `platform-http` or the REST DSL | Through the API gateway |
| Files from partners | `sftp`, `file` or object-storage components, or a Kamelet | Partner credentials held by the entry only |
| EDI | Translation from EDI messages to the published language | Through the file or messaging channel of the partner |

![One channel per partner, one translation per format](/img/diagrams/402-entry-channels-and-profiles.drawio.png)

## Large files

Large files are stored exactly as received. The entry then publishes an event carrying the file's reference and fingerprint ([C4](/principles/c-circulation)), and the flow reads the stored file as a stream. That fingerprint has a second use, since a copy of a file already received is recognized by it and ignored ([E1](/principles/e-reliability)).

![A large file is stored, and the event carries its reference](/img/diagrams/403-entry-large-file.drawio.png)

## Rules

- REST entries are the only APIs published on the API gateway.
- An entry contains no business logic.
- Routes are named `<marker>.<channel>.<object>.<action>`, where the marker is the one of the entry's ecosystem, as in `api.web.order.receive` for the web shop's API and `gateway.edi.orders.receive` for EDI files.
- Each partner has its identified channel and its quotas.

## See also

- [API gateway for north-south traffic](/reference-implementation/api-gateway)
- [File ingestion by reference](/patterns/file-ingestion-by-reference)
- [EDI orders from a distributor](/case-studies/edi-orders-from-a-distributor)
- [Onboarding a new carrier](/case-studies/onboarding-a-carrier)
