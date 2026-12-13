---
title: Event Bus With Apache Kafka
sidebar_position: 6
description: "Apache Kafka as the event bus, with topic naming, one producer per topic, a schema registry, access rights and error queues, and Strimzi examples."
keywords: ["Apache Camel", "Apache Kafka", "Kubernetes", "service mesh", "API gateway", "GitOps"]
image: /img/previews/reference-implementation.png
---

Kafka carries business events between systems, asynchronously and durably. It decouples them, since the ERP publishes its changes once and each interested flow subscribes instead of querying the ERP. The ERP stops being the bottleneck of every flow.

![The Kafka topic erp.item.changed with one producer, named consumer groups and the error queue of the domain](/img/diagrams/34-event-bus.drawio.png)

## Concepts

- **Event-driven architecture.** A system announces what happened ("customer changed") without knowing who listens.
- **Publish and subscribe.** One producer, several independent consumers, each at its own pace.
- **Immutable, replayable log.** Events are kept for a retention period; a new consumer can read the history.
- **Change data capture.** Changes inside a system become events, through a tool such as Debezium or from the connector.
- **Local copy (read model).** A flow keeps its own view of reference data, fed by events.
- **Idempotence.** Processing the same event twice gives the same result. It is mandatory, because an event can be delivered more than once.

![The message key keeps the changes of one object in order](/img/diagrams/384-bus-key-ordering.drawio.png)

## Governance tooling

- An operator such as Strimzi declares topics and access rights in YAML (`KafkaTopic`, `KafkaUser`), versioned in Git.
- A schema registry, Apicurio for example, holds the published languages and checks the compatibility of each new version.
- Access control lists define who may produce and who may consume on each topic.

![A schema is checked before it is published](/img/diagrams/386-bus-schema-compatibility.drawio.png)

## Rules

- Topics are named `<source>.<object>.<event>`, where the source is the system for a fact its connector publishes (`erp.customer.changed`) and the domain for a fact a flow owns (`sales.order.created`). The full set of rules is in [Naming Kafka topics, consumer groups and schemas](/naming/ecosystems/kafka-topics-and-consumer-groups).
- One producer per topic, either the connector of the source system or the flow that owns the fact. Write rights are granted to that producer only ([B4](/principles/b-contracts-and-data)).
- No topic without a registered schema and an owner.
- Schemas evolve with backward compatibility. A breaking change creates a new versioned topic, `erp.item.changed.v2`, and a period of double publication ([B3](/principles/b-contracts-and-data)).
- Consumer groups are named `<application>.<purpose>`, so that the list of groups tells who reads what.
- Each domain has its error queue, watched, from which failed events can be replayed ([E3](/principles/e-reliability)).

![One topic, several named groups, each at its own pace](/img/diagrams/385-bus-consumer-groups.drawio.png)

## Concrete form

| Concern | Where it is handled | Resource |
|---|---|---|
| Contract | Schema registry | Avro or JSON Schema, backward compatibility enforced |
| Existence of the topic | Kafka operator | `KafkaTopic` declared in Git, with partitions and retention |
| Who produces, who consumes | Kafka operator | `KafkaUser` with access rights per topic and per consumer group |
| Order of events | Producer | Message key = business identifier, such as customer number or item code |
| Reliable publication | Connector | Outbox pattern or change capture, so that no event is lost or invented |
| Duplicates | Consumer | Idempotent processing |
| Failures | Consumer | Retries, then the error queue of the domain |

## A topic and an access, declared

The item topic, owned by the ERP team, and the read access of the catalog flow:

```yaml
apiVersion: kafka.strimzi.io/v1beta2
kind: KafkaTopic
metadata:
  name: erp.item.changed
  namespace: kafka
  labels:
    strimzi.io/cluster: integration
    owner: erp-team
    criticality: "2"
spec:
  partitions: 6
  replicas: 3
  config:
    retention.ms: "604800000"   # 7 days, allows replay
---
apiVersion: kafka.strimzi.io/v1beta2
kind: KafkaUser
metadata:
  name: catalog-flow
  namespace: kafka
  labels:
    strimzi.io/cluster: integration
spec:
  authentication:
    type: tls
  authorization:
    type: simple
    acls:
    - resource:
        type: topic
        name: erp.item.changed
        patternType: literal
      operations: [Read, Describe]
    - resource:
        type: group
        name: catalog-flow.items
        patternType: literal
      operations: [Read]
```

Partitions and retention are example values, to size on the volumes. The `KafkaUser` of the catalog flow is the result of an access request that the e-commerce team proposed and the ERP team, as owner of the topic, approved.

![A read access is a pull request approved by the owner of the topic](/img/diagrams/390-bus-declared-access.drawio.png)

## Two styles of event

| Style | What it carries | When to use it |
|---|---|---|
| Notification | What changed, as in "item 4711 changed". The consumer calls the connector back for the detail | Rarely, since it brings back the synchronous calls that events were meant to remove |
| State transfer | The complete object in the published language | The default for reference data ([C3](/principles/c-circulation)) |

![Notification or state transfer](/img/diagrams/388-bus-event-styles.drawio.png)

## Initializing a new consumer

A consumer that arrives after years of events does not replay them all. It starts from a compacted topic, which keeps the last state of each key, or from an initial extraction provided by the connector, then follows the events from that point. The retention of the topic is chosen so that a consumer down for a few days can catch up without a new extraction.

![A new consumer starts from a state, then follows the events](/img/diagrams/389-bus-initializing-a-consumer.drawio.png)

## Error queues

A consumer that fails on an event retries it a limited number of times, then moves it to the error queue of the consumer's domain (`logistics.dlq` for `logistics-flow`, `sales.dlq` for a sales consumer), with the reason and the chain identifier. The owner of the consumer is alerted, fixes the cause and replays the event from the queue. An error queue has its own alert on size and age, so that it does not become a place where events are forgotten.

![A failed event ends in the error queue, then is replayed](/img/diagrams/387-bus-error-queue.drawio.png)

## See also

- [C · Circulation](/principles/c-circulation)
- [Reference data distributed by events](/patterns/reference-data-by-events)
- [Shared item master](/case-studies/shared-item-master)
