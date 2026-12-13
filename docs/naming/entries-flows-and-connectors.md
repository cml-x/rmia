---
title: "Naming Entries, Business Flows and Connectors"
sidebar_label: "Entries, flows, connectors"
sidebar_position: 2
description: "How to name entries by channel, business flows by domain and process, connectors by system instance and object set, and their routes and operations."
keywords: ["naming conventions", "integration naming", "Kafka topic naming", "Apache Camel route naming", "integration catalog", "integration architecture"]
image: /img/previews/naming.png
---

Three roles, three patterns. An entry is named after the channel it opens and marked with the word of its ecosystem, a business flow after the domain whose process it carries, a connector after the system it gives access to. The patterns follow from the [component boundaries](/model/component-boundaries). A component is named after the thing that changes it, so that a typical change points to one name.

![An entry is named after its channel, a flow after its domain, a connector after its system](/img/diagrams/470-naming-three-roles.drawio.png)

| Role | Pattern | Examples | Named after |
|---|---|---|---|
| Entry | `<channel>-<marker>`, the marker being `-api`, `-gateway`, `-mcp`, or `-entry` as fallback | `web-api`, `edi-gateway`, `assistant-mcp` | The way emitters reach the estate, then the ecosystem of its protocol |
| Business flow | `<domain>-flow`, or `<domain>-<process>-flow` | `sales-flow`, `billing-flow`, `sales-returns-flow` | The domain, then the process when there are several |
| Connector | `cnx-<system>`, or `cnx-<system>-<object set>` | `cnx-atlas`, `cnx-orion-sales`, `cnx-orion-finance` | The system instance, then the coherent set of objects |
| Route or operation | `<role>.<scope>.<object>.<action>` | `api.web.order.receive`, `flow.sales.order.create`, `cnx.orion.customer.read` | The component, the object, the action |

## Entries

An entry is named `<channel>-<marker>`. The channel is a code of the channel vocabulary: `web`, `mobile`, `b2b`, `edi`, `assistant` for AI assistants and agents ([Agent tool access through an entry](/ai-and-agents/agent-tool-access-through-an-entry)). The marker is the word the ecosystem of the protocol expects, from the closed list of the catalog ([N1](/naming/naming-rules#n1--the-name-states-the-role)). It is `-api` for REST and webhooks, `-gateway` for file, EDI and queue listeners opened to partners, `-mcp` for an MCP server, and `-entry` where no usage exists. `b2b-api` and `b2b-gateway` can live side by side, as one channel with two formats and two translations.

A new partner on an existing channel is a configuration of the entry, never a new entry. When a second distributor starts sending EDI orders, `edi-gateway` gains a partner profile (its identifiers, its message variants, its quota), and the name stays. Creating `edi-distributor2-gateway` would duplicate the translation of a format, which [A2](/principles/a-separation-of-responsibilities) forbids, and the estate would end with one entry per partner and as many slightly different mappings.

Splitting an entry is legitimate when the channel itself differs, since a B2B API with its own security model and quotas is not the web shop's API. Then the channel vocabulary gets a new code (`b2b`), and the entry becomes `b2b-api`. The protocol never stands in for the channel, because `api-entry` or `rest-api` says how emitters arrive, not who they are.

![A new partner is a profile of the entry; a new channel is a new entry](/img/diagrams/471-naming-entries.drawio.png)

## Business flows

A business flow is named `<domain>-flow` when the domain has one process to orchestrate, and `<domain>-<process>-flow` when it has several that change for different reasons. The name is `sales-flow` at first, then `sales-orders-flow` and `sales-returns-flow` when returns get their own rules, their own owner on the business side and their own release rhythm.

A flow never carries the names of the systems it links. "ERP-CRM flow" describes a cable, and it changes every time either system changes; [Component boundaries per role](/model/component-boundaries) lists that division as a smell. If a flow can only be described by two system names, the question is which process it serves; the answer is its name.

Should the process segment be added from the start, to be safe? Usually not. A domain with a single process reads better with the short name, and the split, when it comes, is a governed rename ([N4](/naming/naming-rules#n4--a-name-lives-as-long-as-the-component)) of one component into two.

![A flow named after its domain, then split by process when the domain grows](/img/diagrams/472-naming-flows.drawio.png)

## Connectors

A connector is named `cnx-<system>` when its system has a single connector, and `cnx-<system>-<object set>` when [A3](/principles/a-separation-of-responsibilities) splits the access to a large system into coherent sets of objects, each with its own owner and its own load profile. A large ERP typically ends with `cnx-orion-sales` (orders, customers, prices), `cnx-orion-finance` (invoices, payments) and `cnx-orion-stock`.

`cnx-orion` is the short form for an estate whose ERP has a single connector. Outside this section, the examples of the site write `cnx-erp` with the role code, because they stay neutral about the organization; the [ERP replacement](/case-studies/erp-replacement) and [single access to a core system](/patterns/single-access-to-a-core-system) pages, which deal with the split, use the long form.

The connector carries the application code of the instance, the name the portfolio or the CMDB already gives it, hence `cnx-orion-sales` for the group's SAP S/4HANA called Orion and `cnx-atlas` for the WMS called Atlas. Its topics carry the role code (`erp.item.changed`), so that the next ERP changes the connectors and no consumer. A system the organization never named takes its role code in both places, as `cnx-crm-sales` does. Neither the vendor nor the product is a code, and `cnx-sap` tells nothing about which of the group's SAP systems is behind it. Partners with a connector of their own (a partner reached through its API or its file server) take their partner code, which gives `cnx-distributor`.

![One connector per coherent set of objects of a system instance](/img/diagrams/473-naming-connectors.drawio.png)

## Routes and operations

Inside a component, routes are named `<role>.<scope>.<object>.<action>`, as in `api.web.order.receive`, `flow.sales.order.create` and `cnx.orion.customer.read`. The first two segments repeat the component's own name, which makes a route recognizable in a log or a trace without context; the last two are the object and the verb of the published language ([N3](/naming/naming-rules#n3--words-come-from-the-published-language)).

Connector operations follow the same words. The contract of `cnx-orion-sales` exposes `customer.read`, `order.create` and `price.read` (never the names of the remote function modules or tables). A flow developer reads the contract and understands it; the ERP team keeps the freedom to change what is behind each operation.

Verbs come from a short list kept with the published language. `read`, `create`, `update`, `cancel` cover most requests; process verbs such as `receive`, `release` or `refund` are added when the domain uses them, with the meaning the domain gives them.

![A route name repeats its component, then names the object and the verb](/img/diagrams/474-naming-routes.drawio.png)

## Countries, subsidiaries and business lines

Groups that operate worldwide meet the same five situations again and again. In each one, the question is the one of [N2](/naming/naming-rules#n2--the-scope-is-a-domain-a-system-or-a-channel): does the component differ per country, subsidiary or business line, or is it one component deployed in several places?

**One ERP instance per country.** The French and German subsidiaries each run their own SAP system, with their own customizing and their own support team. They are two systems with their own application codes, `vega` and `helios`, and their connectors follow as `cnx-vega-sales` and `cnx-helios-sales`. Their facts differ too, so their topics take the role code with the country, `erp-fr.invoice.issued` and `erp-de.invoice.issued`. The qualifier goes where the difference is, and nowhere else.

**One global ERP with company codes.** The group runs a single ERP instance in which each country is a company code. There is one system and one connector, `cnx-orion-sales`. The country travels in the data (the company code field of the published language, and the key of the message when consumers partition by it), never in the name. Adding `cnx-orion-sales-fr` would announce a second connector that does not exist and split the access rights of one component in two.

**A sub-domain.** Returns have their own rules, their own owner on the business side and their own release rhythm. They become a sub-domain of sales, `sales-returns`, with its flow `sales-returns-flow`. A sub-domain is a business division, the same in every country; it never encodes geography.

**A domain run differently per business line.** A retail business sells from stock with card payments; a wholesale business sells on credit with negotiated prices and delivery schedules. If the two processes differ in rules and in owners, they are two flows, `sales-retail-flow` and `sales-wholesale-flow`. If they share the process and differ by parameters (price list, payment terms), there is one `sales-flow` and the business line is a field of the order.

**A process required by one country.** Mandatory electronic invoicing through a government platform applies in some countries and not others, with rules set by each authority. The French variant is a flow of its own, owned by the French billing team and named `billing-einvoicing-fr-flow`, built as `<domain>-<process>-<qualifier>-flow`. Its counterpart for another country is another flow, because the regulation, the platform and the owner differ.

| Situation | Name | What carries the country, entity or business line |
|---|---|---|
| ERP instance per country | `cnx-vega-sales`, `cnx-helios-sales` | The application code; the country on the topics' role code |
| One global ERP | `cnx-orion-sales` | Company code in the message and the key |
| Sub-domain | `sales-returns-flow` | Not applicable, it is a business division |
| Business lines with different processes | `sales-retail-flow`, `sales-wholesale-flow` | The domain segment |
| Business lines with one process | `sales-flow` | A field of the published language |
| Country-specific regulation | `billing-einvoicing-fr-flow` | The qualifier after the process |
| Same flow in three regions | `sales-flow` | The regional cluster and the `region` label |

Entries follow the same logic. A web shop per country with the same contract is one `web-api`, deployed in each region; a country whose partners must connect through a national exchange network, with its own protocol and certificates, gets its own entry, for instance `edi-br-gateway`.

![Five situations of a group, and where the country, entity or business line goes in each](/img/diagrams/451-naming-group-situations.drawio.png)

## Names that point to a problem

| Name seen | What it suggests | Name after correction |
|---|---|---|
| `erp-crm-sync` | A flow divided by pair of systems | `customer-flow`, or the connectors `cnx-orion` and `cnx-crm` publishing their facts |
| `cnx-sap`, `cnx-s4` | The product named in place of the instance | `cnx-orion`, the application code |
| `edi-distributor2-gateway` | One entry per partner, duplicated mapping | `edi-gateway` with a partner profile |
| `sales-flow-v2` | A version in a component name | `sales-flow`, with versioned contracts |
| `order-service` | No role marker, so no policy can apply | `sales-flow` or `cnx-orion-sales`, depending on what it does |
| `cnx-orion-team-blue` | A team in place of an object set | `cnx-orion-sales` |

![Six names that point to a design problem, and their corrected form](/img/diagrams/475-naming-smells.drawio.png)

## See also

- [Naming rules for integration components](/naming/naming-rules)
- [Naming Kafka topics, consumer groups and schemas](/naming/ecosystems/kafka-topics-and-consumer-groups)
- [Component boundaries per role](/model/component-boundaries)
- [Camel business flows](/reference-implementation/camel-business-flows)
