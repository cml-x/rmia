---
title: "Naming Kafka Topics, Consumer Groups and Schemas"
sidebar_label: "Kafka topics"
sidebar_position: 1
description: "Kafka topic names for events, commands, versions and error queues, with consumer groups, Kafka users and schema subjects derived from them."
keywords: ["naming conventions", "integration naming", "Kafka topic naming", "Apache Camel route naming", "integration catalog", "integration architecture"]
image: /img/previews/naming.png
---

In the model, the event bus is named after its function, without a product. In practice we are a Kafka shop. Components that talk by events meet in a topic of a Kafka cluster, and the names below are written for Kafka (topics, consumer groups, users, schema subjects). Another broker would keep the grammar and adapt the separators.

No other name of the estate has as many readers. Producers, consumers, the owners of access rights, the schema registry, monitoring and the auditors who follow a piece of data all start from it.

![An event topic is named after its source, its object and what happened](/img/diagrams/476-naming-topic-anatomy.drawio.png)

| Element | Pattern | Example |
|---|---|---|
| Event topic | `<source>.<object>.<event>` | `erp.item.changed`, `sales.order.created` |
| Command topic | `<system>.<operation>.requested` | `erp.extraction.requested` |
| Outcome topics | `<system>.<operation>.ready`, `<system>.<operation>.failed` | `erp.extraction.ready` |
| New major version | `<topic>.v<n>` | `erp.item.changed.v2` |
| Error topic | `<domain>.dlq` | `sales.dlq` |
| Consumer group | `<component>.<purpose>` | `catalog-flow.items` |
| Kafka user | `<component>` | `cnx-orion-sales`, `catalog-flow` |
| Schema subject | `<topic>-value` | `sales.order.created-value` |

## Events

An event topic is named `<source>.<object>.<event>`, with the event as a past participle such as `changed`, `created`, `cancelled` or `issued`. Who owns the fact decides the source segment ([B4](/principles/b-contracts-and-data)):

- when a connector publishes a fact of its system, the source is the **role code** of the system, as in `erp.item.changed` and `erp.customer.changed`. The fact belongs to the ERP; the connector, named after the instance (`cnx-orion-sales`), only makes it public. When Orion is replaced, the producer changes and the topic stays;
- when a business flow publishes a fact it owns, the source is the **domain code**, which gives `sales.order.created`, `billing.invoice.issued`, `pricing.price.active`.

Elsewhere on this site the pattern reads `<system or domain>`; this rule settles it. Ask who would be called if the fact were wrong. For a changed item, the ERP team; for a created order, the owner of the sales domain. Since a topic has exactly one producer, its first segment and its producer always agree, and the ACL that grants write access can be read off the name.

Past tense, because a fact has happened and cannot be refused. `sales.order.create` would read as a request, and a consumer might expect to be able to say no.

![The source of an event topic is the system for a system fact, the domain for a business fact](/img/diagrams/477-naming-topic-source.drawio.png)

## Commands and their outcomes

The [command and event pair](/patterns/command-event-pair) uses three topics around one operation of a system. `erp.extraction.requested` carries the command, `erp.extraction.ready` and `erp.extraction.failed` carry the outcome. Its name starts with the system that performs it, since that system's connector is the only consumer that acts on it; the outcomes come from the same connector, so the same source segment fits both sides.

Requested, ready and failed are three words fixed for the whole estate. An operator scanning a topic list sees at once which topics are commands awaiting an answer, and an alert can watch any `*.requested` topic for messages without a matching outcome after the deadline of the wait ([E5](/principles/e-reliability)).

![A command topic and its two outcome topics share the system and the operation](/img/diagrams/478-naming-command-topics.drawio.png)

## Versions and error topics

Compatible changes keep the topic.

A breaking change creates `<topic>.v2` beside the current one, with a period of double publication ([B3](/principles/b-contracts-and-data)); the first version keeps its name without suffix, so that nothing has to be renamed on the day a second version appears.

Each domain has one error topic, `<domain>.dlq` (`sales.dlq`, `billing.dlq`), where its consumers move the events they could not process after their retries, with the reason and the chain identifier ([E3](/principles/e-reliability)). Error topics belong to the domain of the consumer, never to the source of the event, so an event of `erp.item.changed` that `catalog-flow` fails on lands in `catalog.dlq`, watched by the team that can fix the consumer.

![A breaking change opens a .v2 topic; a failed event lands in the error topic of the consumer's domain](/img/diagrams/479-naming-versions-dlq.drawio.png)

## Consumer groups and Kafka users

A consumer group is named `<component>.<purpose>`, for example `catalog-flow.items` and `logistics-flow.orders`. With the consuming component as prefix, a group's lag can be traced to its owner without a lookup; the purpose tells apart two groups of the same component on different topics.

A component's Kafka user is the component's name, with no prefix or suffix ([N7](/naming/naming-rules#n7--one-name-per-element-everywhere)). Access rules then read as sentences: `cnx-orion-sales` writes `erp.customer.changed`; `catalog-flow` reads `erp.item.changed` in the group `catalog-flow.items`. In Kafka, a prefixed ACL on `catalog-flow.` grants the component all of its groups at once.

![One topic, two consumer groups named after their components](/img/diagrams/480-naming-consumer-groups.drawio.png)

## Schema subjects

Subjects in the schema registry derive from the topic name (the topic name strategy). The schema of `sales.order.created` is registered under `sales.order.created-value`, the schema of its key under `sales.order.created-key`. No naming decision is left to make, and the link between a topic and its contract cannot drift.

Inside the schema, the record name follows the published language of the domain (`sales.OrderCreated`, for instance), which lets the same event type be found by its business name in the registry.

![The subject of a schema is derived from the name of its topic](/img/diagrams/481-naming-schema-subjects.drawio.png)

## Countries, entities and regional clusters

A topic carries a country or an entity in its name only when the fact itself belongs to a separate system or a separate process of that country. The qualifier then comes with the source segment, because it is part of the system or domain code. `erp-fr.invoice.issued` is published by the connector of the French ERP instance, `erp-de.invoice.issued` by the German one. With a single global ERP, there is one topic, `erp.invoice.issued`, and the company code travels in the key and in a header, where consumers filter and partition on it.

Why not a leading entity segment, such as `fr.erp.invoice.issued`? Because it separates the qualifier from the system it qualifies, and because it breaks the reading of the first segment as the producer's scope. With `erp-fr.` as the first segment, the prefixed ACL `erp-fr.` grants exactly what `cnx-vega-sales` and its sibling connectors may write, and a consumer interested in all French ERP facts subscribes to one prefix.

![The qualifier travels with the role code when the system differs, in the key when it does not](/img/diagrams/452-naming-topic-entity.drawio.png)

Large groups rarely run a single Kafka cluster. A common layout has a cluster per region (EMEA, APAC, Americas), close to the systems and within the data-residency rules of each region, and a group cluster that receives the facts shared worldwide. Topic names do not change with the cluster. `sales.order.created` is called the same on the EMEA cluster and on the APAC cluster, and the region is the cluster's property, recorded in the catalog. A fact that must not leave its region (personal data under a residency rule) simply is not replicated; its name says nothing about it, its catalog entry does.

Replication between clusters is where the tool may impose a name. MirrorMaker 2, with its default replication policy, prefixes each mirrored topic with the alias of the source cluster, giving `emea.erp-fr.invoice.issued` on the group cluster. The identity replication policy keeps the original name. Keep the name whenever each topic has a single producing cluster, which the rule of one producer per topic already guarantees; consumers then read the same name everywhere. Accept the alias prefix where the tool or the topology requires it (two regions producing the same topic name in an active-active setup), and take the alias from the region vocabulary, so that `emea.` means the same thing in a topic name, a cluster name and a label.

Consumer groups keep `<component>.<purpose>` in every region. Offsets are stored per cluster, so `catalog-flow.items` on the EMEA cluster and `catalog-flow.items` on the APAC cluster do not interfere. Only when two deployments of the same component read the same cluster and must each receive every event do they need distinct groups; the region then goes at the end of the purpose, as in `catalog-flow.items-emea` and `catalog-flow.items-apac`.

| Situation | Topic name | Where the region or entity is |
|---|---|---|
| Same fact produced in each regional cluster | `sales.order.created` everywhere | The cluster |
| Fact of a country's own ERP | `erp-fr.invoice.issued` | The role code with the country |
| Fact of a global ERP, per company | `erp.invoice.issued` | Key and header |
| Mirrored to the group cluster, identity policy | `erp-fr.invoice.issued` | Origin cluster in the catalog |
| Mirrored, default policy imposed | `emea.erp-fr.invoice.issued` | Prefix from the region vocabulary |
| Data kept in its region | `crm.customer.changed`, not replicated | Residency rule in the catalog |

![Regional clusters, a group cluster, and what replication does to topic names](/img/diagrams/453-naming-regional-clusters.drawio.png)

## What never goes in a topic name

| Left out | Why | Where it lives instead |
|---|---|---|
| The environment (`prod`, `test`) | The same component moves from one environment to the next unchanged | The cluster, or a cluster per environment |
| The team | Teams change, facts stay | The catalog entry of the topic |
| The consumer | A topic does not know its consumers ([C2](/principles/c-circulation)) | Consumer groups and their ACLs |
| The producing application's technical name | It would leak the system's vocabulary ([A1](/principles/a-separation-of-responsibilities)) | The Kafka user, which is the component name |
| A date or a project code | They age within months | The catalog and the change request |

A cluster shared between environments is sometimes unavoidable. A prefix such as `test.` added by the platform, outside the name the component knows, then keeps the topic name of the code identical from one environment to the other.

![The environment belongs to the cluster, never to the topic name](/img/diagrams/482-naming-topic-environment.drawio.png)

## See also

- [Kafka event bus](/reference-implementation/event-bus)
- [Command and event pair](/patterns/command-event-pair)
- [Naming rules for integration components](/naming/naming-rules)
- [Contracts and data (principles B1 to B4)](/principles/b-contracts-and-data)
