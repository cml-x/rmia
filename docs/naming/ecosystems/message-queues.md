---
title: "Naming Message Queues (JMS, IBM MQ, AMQP)"
sidebar_label: "Message queues"
sidebar_position: 5
description: "Names for queues, reply and backout queues, queue managers, vhosts, exchanges and routing keys when a system still speaks JMS, IBM MQ or AMQP."
keywords: ["naming conventions", "integration naming", "Kafka topic naming", "Apache Camel route naming", "integration catalog", "integration architecture"]
image: /img/previews/naming.png
---

Kafka carries the events between domains. Queues have not disappeared for all that. A warehouse system bought fifteen years ago may speak IBM MQ and nothing else, a mainframe application may expect a JMS request and answer on a reply queue, and a transport management system may only publish on an AMQP exchange. The model's answer is to keep those queues where they belong, on the system side of a connector or an entry, as the private transport between one component and one system.

That position decides most of the names below. A queue that only `cnx-atlas` reads needs a name that the WMS team and the connector team understand, and one that leads to the Kafka topic it feeds. What it never needs is a name designed for twenty consumers, because it will never have them.

![A queue is the private transport of one connector; domains meet on Kafka topics](/img/diagrams/540-mq-private-transport.drawio.png)

| Element | Pattern | Example |
|---|---|---|
| Event queue bridged to Kafka | the name of the topic it feeds | `wms.shipment.dispatched` |
| Request and reply queues | `<system>.<operation>.request`, `.reply` | `wms.stock.read.request`, `wms.stock.read.reply` |
| Backout queue | `<queue>.backout` | `wms.shipment.dispatched.backout` |
| Queue manager | `qm-<application code>`, or `qm-<region>` for a shared hub | `qm-atlas`, `qm-boreal`, `qm-emea` |
| RabbitMQ virtual host | `<system>` | `wms` |
| AMQP exchange | `<source>.events` or `<system>.commands` | `tms.events` |
| AMQP routing key | `<object>.<event>` | `shipment.tracked` |
| AMQP consumer queue | `<component>.<purpose>` | `cnx-tms.shipments` |

## Queues are private, topics are shared

The rule that matters more than any name is that a queue is read by one component. Once a second domain wants the shipments of the WMS, it subscribes to `wms.shipment.dispatched` on Kafka, where the event has an owner, a schema and access rights ([C2](/principles/c-circulation), [B4](/principles/b-contracts-and-data)). Opening the queue to `logistics-flow` and then to `billing-flow` would rebuild the bus between domains on a transport that was chosen for one system, and every consumer would end up depending on the WMS's message format, which [A1](/principles/a-separation-of-responsibilities) forbids.

That is why queue names stay close to the system. They name the system as the source, never a domain that consumes, and never the consumer itself, except on AMQP, where the queue is the consumer's own buffer (see below).

## Event queues carry the name of their topic

When `cnx-atlas` reads a queue and publishes each message as an event, both ends take the same name, queue `wms.shipment.dispatched` on `qm-atlas` and topic `wms.shipment.dispatched` on Kafka. The pattern is the one of [Kafka topics](/naming/ecosystems/kafka-topics-and-consumer-groups), made of system, object and event as a past participle.

Is a shared name not confusing? In practice it is the opposite. The on-call engineer who sees a backlog on the queue knows at once which topic will stop moving, and the catalog holds one entry for the fact, with the queue recorded as its private source. The object and the event come from the published language even when the WMS calls the message `SHPCONF` internally ([N3](/naming/naming-rules#n3--words-come-from-the-published-language)); the internal message code goes in the connector's configuration.

IBM MQ accepts names of up to 48 characters, in upper and lower case, with dots. Many existing estates write queue names in capitals (`WMS.SHIPMENT.DISPATCHED`). Where the queue manager is shared with older applications that already follow that habit, capitals are acceptable for the queue alone, provided the words and their order are the same as the topic's; the catalog then records both spellings.

![A queue carries the same name as the topic it feeds](/img/diagrams/541-mq-queue-anatomy.drawio.png)

## Request and reply queues

Some systems answer a question only through a pair of queues. The pair is named after the operation of the connector's contract, with `.request` and `.reply` appended, so the operation `stock.read` of `cnx-atlas` uses `wms.stock.read.request` and `wms.stock.read.reply`. The correlation identifier of the request travels in the message header (`JMSCorrelationID`), never in a queue name.

A dynamic reply queue created by the client library (`AMQ.5F3A…` on IBM MQ, a temporary queue on JMS) has no name to govern. Use a named reply queue when the system needs one configured in advance, or when replies must survive a restart of the connector.

![A synchronous exchange over MQ takes one request queue and one reply queue per operation](/img/diagrams/542-mq-request-reply.drawio.png)

## Backout queues and error topics

Two kinds of failure, two places. A message the connector cannot even read (malformed, wrong encoding) is moved by the queue manager to the backout queue once it has been delivered more times than the backout threshold (`BOTHRESH` on IBM MQ). It is named after its queue with `.backout`, it belongs to the connector's owner, and it is watched like any error queue.

A message that was read, translated and published, then failed in a business flow, is a different problem, and it lands in the error topic of the consumer's domain on Kafka (`logistics.dlq`), as described for [error topics](/naming/ecosystems/kafka-topics-and-consumer-groups#versions-and-error-topics). Mixing the two would send a WMS encoding problem to the logistics team, or a business refusal to the WMS team.

The queue manager's own dead-letter queue (`SYSTEM.DEAD.LETTER.QUEUE` by default) keeps its product name. It catches messages that could not be delivered to any queue, which is an infrastructure incident and belongs to whoever runs the queue manager.

![A poison message stops in the backout queue; a failed business event goes to the domain's error topic](/img/diagrams/543-mq-backout-and-dlq.drawio.png)

## Queue managers, virtual hosts and regions

A queue manager dedicated to a system instance takes its application code, giving `qm-atlas` for the WMS called Atlas, or `qm-wms` if the WMS has no name. When a group runs two warehouse systems after an acquisition, the instances already have codes (`atlas`, `boreal`), so their queue managers are `qm-atlas` and `qm-boreal`; no qualifier is needed, because the application codes already differ ([N2](/naming/naming-rules#n2--the-scope-is-a-domain-a-system-or-a-channel)). A hub shared by several systems of a region is named after the region (`qm-emea`), like the regional clusters of the [platform](/naming/projects-repositories-and-environments).

IBM MQ limits a queue manager name to 48 characters and many sites keep them in capitals (`QM_WMS_FR`). Keep whatever casing the platform imposes and the same words.

The environment never appears in the name. `qm-atlas` in acceptance and `qm-atlas` in production run on different hosts, as `sales-flow` runs in different clusters. A team name never appears either, since the queue manager outlives the team that installed it.

Channels between queue managers read from sender to receiver, `atlas.to.emea`, which is what an operator needs to know when a channel goes into retry. On RabbitMQ the equivalent unit is the virtual host, one per system instance (`wms`, `wms-fr`), which keeps the permissions of one system's queues apart from another's.

![A queue manager is named after the system instance it serves, a shared one after its region](/img/diagrams/544-mq-managers-regions.drawio.png)

## AMQP exchanges, routing keys and queues

AMQP splits what Kafka keeps in one topic name. The exchange takes the source (`tms.events` for the events of the transport management system); the routing key takes the object and the event (`shipment.tracked`), so that the exchange and the key, read together, give the topic name `tms.shipment.tracked`. The bridge publishes under that topic name.

Queues on AMQP are a different object, because each consumer binds its own queue to the exchange. Such a queue belongs to its consumer, so it is named like a consumer group, `<component>.<purpose>`, here `cnx-tms.shipments`. That is the one place in this page where a component name appears in a queue name, and it is consistent with the rule, because the queue is the connector's private buffer. A second binding for `logistics-flow` would be the shortcut the first section rules out; the logistics flow reads `tms.shipment.tracked` on Kafka.

![On AMQP the exchange takes the source, the routing key the fact, the queue its consumer](/img/diagrams/545-mq-amqp-exchange.drawio.png)

## Chain codes in messages

The chain code of the [codification](/naming/codification-of-integration-chains) travels in a message property (a JMS property or an MQ message property, a header on AMQP), next to the chain identifier of the execution. A queue name never carries it. One queue can serve several chains, and a chain survives the replacement of its queues.

## Names that point to a problem

| Name seen | What it suggests | What to check |
|---|---|---|
| `LOGISTICS.SHIPMENTS.IN` | A queue named after a consuming domain | Whether other domains read it; they should read the Kafka topic |
| `wms.to.billing` | A queue used as a point-to-point link between a system and a domain | A connector and an event topic are missing |
| `wms.shipment.dispatched.prod` | The environment in a name | The host or the configuration should carry it |
| `qm-logistics-team` | A team in a name | The system instance it serves |
| `SHPCONF.QUEUE` | The system's internal message code exposed | Translation into the published language in the connector |
| `wms.stock.read.reply.2` | A second reply queue added beside the first | Correlation identifiers, or a version on the operation |

## See also

- [Naming Kafka topics, consumer groups and schemas](/naming/ecosystems/kafka-topics-and-consumer-groups)
- [Naming rules for integration components](/naming/naming-rules)
- [Single access to a core system](/patterns/single-access-to-a-core-system)
- [Command and event pair](/patterns/command-event-pair)
- [Circulation of data between components](/principles/c-circulation)
