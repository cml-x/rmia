---
title: "Naming Rules for Integration Components (N1 to N7)"
sidebar_label: "Naming rules"
sidebar_position: 1
description: "Seven rules for naming entries, flows, connectors, topics and routes so that a name states the role, the scope and the owner of a component."
keywords: ["naming conventions", "integration naming", "Kafka topic naming", "Apache Camel route naming", "integration catalog", "integration architecture"]
image: /img/previews/naming.png
---

At 3 a.m., the on-call engineer has an alert, a log line and a topic lag. What they read first is a name. If `cnx-orion-sales` is lagging, they know without opening anything that a connector is involved, that the ERP is behind it and that the sales objects are concerned; the catalog then gives them the team to call. If the same component were called `sync-v2-final`, every one of those answers would need a search.

Names are the cheapest documentation an estate has, and the only one that is copied everywhere, into deployments, repositories, Kafka access lists, dashboards, alert rules and change requests. The seven rules below make a name carry the facts the model cares about (role, scope, object, owner) and keep that name the same wherever it appears.

![A name reads from left to right, from the role to the scope, the object, then the action or the event](/img/diagrams/460-naming-grammar.drawio.png)

## The grammar of a name

Every name in an integration estate is built from the same four segments, in the same order. Some segments are absent depending on the element named.

| Segment | What it says | Taken from | Examples |
|---|---|---|---|
| Role marker | Which role of the model the element plays | A closed list declared in the catalog; the model requires one per role | `cnx-`, `-flow`, and for entries `-api`, `-gateway`, `-mcp` or `-entry` |
| Scope | The domain, the system or the channel the element belongs to | Controlled vocabularies of the catalog | `sales`, `orion`, `erp`, `b2b`, `edi` |
| Object | The business object concerned | Published language of the domain | `order`, `item`, `customer` |
| Action or event | What is done, or what happened | Published language, verb or past participle | `create`, `read`, `created`, `changed` |

Two refinements attach to the scope when an organization needs them. A sub-domain extends the domain (`sales-returns` inside `sales`). An organizational qualifier (a country, a region, a legal entity, a business line) extends the role code or the domain code it qualifies, as in `erp-fr` and `sales-retail`. Both are optional, and the next section says when a qualifier is allowed at all.

A deployed component carries the first two segments (`sales-flow`, `cnx-orion`). A route or a connector operation adds the object and the action (`flow.sales.order.create`). A topic is a fact and not a component, so it has no role marker and starts at the scope (`sales.order.created`).

Why separate segments rather than free words? Because each segment answers a question someone asks in an incident, a review or an audit, and because a tool can split them. A dashboard groups by scope, an access policy matches on the role marker, a lineage graph links an event to its producer by its first segment.

![Each segment of a name answers one question asked during an incident](/img/diagrams/461-naming-segments-questions.drawio.png)

## Controlled vocabularies

The scope and the object come from lists the organization keeps in its catalog, each with an owner ([F1](/principles/f-governance)):

| Vocabulary | Content | Owner | Example entries |
|---|---|---|---|
| Domain codes | The business domains of the organization | Architecture, with the domain owners | `sales`, `billing`, `pricing`, `logistics`, `catalog` |
| Application codes | Each system instance, under the name the application portfolio already gives it | Owner of each system, through the portfolio or the CMDB | `orion` (the group's SAP S/4HANA), `atlas` (a WMS), `vega`, `helios` |
| Role codes | What a system is to its consumers, stable when the product changes | Group architecture | `erp`, `wms`, `crm`, `tms`, `hr` |
| Channel codes | The audiences through which emitters reach the estate | Owners of the entries | `web`, `mobile`, `b2b`, `edi`, `assistant` |
| Role markers | The words that mark each role, entries included (see N1) | Group architecture | `cnx-`, `-flow`, `-api`, `-gateway`, `-mcp`, `-entry` |
| Partner codes | External organizations with their own connector or entry configuration | Owner of the partner relationship | `distributor`, a carrier code |
| Country codes | ISO 3166-1 alpha-2, in lowercase | Fixed by the standard | `fr`, `de`, `br`, `jp` |
| Region codes | The regions the group is organized in, defined once | Group architecture | `emea`, `apac`, `amer` |
| Entity codes | Legal entities and subsidiaries, defined by the group | Group finance or architecture | `acq` for an acquired company, a short code per subsidiary |
| Business line codes | Sectors or business lines the group reports on | Group architecture | `retail`, `wholesale` |
| Business objects | The nouns of each published language | Owner of each domain | `order`, `invoice`, `item`, `price` |

A new code enters a list through a change approved by the list's owner, like any other declaration. Free invention of codes in a pull request is the usual way two words for one thing appear (`client` next to `customer`, `article` next to `item`), and the review is the place to stop it.

Systems get two codes because they are named for two audiences. Everything bound to the instance (its connectors, its technical users, its RFC destinations, its database accounts, its Kafka users) carries the application code, the name the organization already uses for that system in its portfolio. An on-call engineer looking for `cnx-orion-sales` finds Orion in the CMDB, with its support contract and its owner. Everything other components consume carries the role code, so the published topic is `erp.item.changed` and the contract speaks of the ERP. When Orion is replaced, the connectors change name with the system, and no consumer notices ([ERP replacement](/case-studies/erp-replacement)). A system the organization never named takes its role code in both places (`cnx-crm-sales`, `crm.account.changed`). The vendor and the product (SAP, S/4HANA, Salesforce) are attributes in the catalog, never segments of a name, because a product is what the organization bought and the application code is what it runs.

![Names are assembled from vocabularies owned in the catalog](/img/diagrams/462-naming-vocabularies.drawio.png)

## Countries, regions, entities and business lines

A group that operates in forty countries through subsidiaries, with a retail and a wholesale business, is tempted to put all of that in every name. Most of it does not belong there. The test is whether the thing itself differs from one scope to the next, or is the same thing deployed in several places.

| Situation | The thing differs? | Where the qualifier goes | Example |
|---|---|---|---|
| A separate ERP instance per country | Yes, two systems | Application code on the connectors, role code with the country on the topics | `cnx-vega-sales`, `erp-fr.invoice.issued` |
| One global ERP with a company code per country | No, one system | In the data, as the company code in the message | `cnx-orion-sales`, `erp.invoice.issued` with the company in the key |
| A flow required by one country's regulation | Yes, its own rules and owner | Domain or process segment of the flow | `billing-einvoicing-fr-flow` |
| The same flow running in three regions | No, one design deployed three times | Cluster, namespace, labels | `sales-flow` in each regional cluster |
| A process run differently by two business lines | Yes, when rules and owners differ | Domain segment | `sales-retail-flow`, `sales-wholesale-flow` |
| A process shared by business lines, with parameters | No | Configuration and data | `sales-flow`, business line as a field |

Qualifiers come from the vocabularies above, with ISO codes for countries, so that nobody debates whether Great Britain is `uk` or `gb` (it is `gb`), and lists defined by the group for the other qualifiers. N2 states the rule.

![A qualifier enters a name only when the thing itself differs per scope](/img/diagrams/450-naming-qualifier-decision.drawio.png)

## N1 · The name states the role

**Level: must.** A reader can tell from the name alone whether an element is an entry, a business flow, a connector or a topic.

The model fixes that every name shows its role, and that the markers form a closed list declared in the catalog. The words themselves are the organization's choice. Flows end in `-flow` and connectors start with `cnx-`. Entries take the word their ecosystem expects, because the people who build and operate an entry come from that ecosystem:

| Entry reached through | Default marker | Examples | Route prefix |
|---|---|---|---|
| REST, HTTP, GraphQL, webhooks | `<channel>-api` | `b2b-api`, `mobile-api`, `web-api` | `api.` |
| File and EDI listeners (SFTP, FTPS, AS2, OFTP2), a message queue opened to partners | `<channel>-gateway` | `edi-gateway`, `b2b-gateway` | `gateway.` |
| An MCP server for AI assistants and agents | `<channel>-mcp` | `assistant-mcp` | `mcp.` |
| Anything else, or no usage in the ecosystem | `<channel>-entry` | `kiosk-entry` | `entry.` |

One channel can have two entries. `b2b-api` and `b2b-gateway` translate two formats, and [A2](/principles/a-separation-of-responsibilities) asks for one translation per format, not one entry per channel. A connector that exposes REST to the flows stays `cnx-…`; `-api` marks an entry and nothing else, so that a name ending in `-api` always means "reached from outside". The examples elsewhere on this site keep the fallback marker `-entry` and the role code `erp` (`web-entry`, `cnx-erp`), because they stay neutral about ecosystem and product.

These markers let a policy check what the model requires without reading code, namely that a connector never calls a flow synchronously ([C1](/principles/c-circulation)) and that only connectors access a system ([A3](/principles/a-separation-of-responsibilities)). An admission rule that refuses a deployment named `cnx-*` holding credentials for two systems is a few lines; the same check on names such as `order-service` is impossible.

![The role marker lets a policy check the direction of calls from names alone](/img/diagrams/463-naming-n1-role.drawio.png)

## N2 · The scope is a domain, a system or a channel

**Level: must.** The second segment names what the element belongs to in the model. A team, a product brand, a version, an environment or a project code name never takes that place. A country, region, entity or business line qualifies the scope only when the element itself differs for that scope; an element that is merely deployed in several places keeps one name, and the place goes into its configuration and labels, or follows from its cluster.

Teams reorganize, products are replaced, projects end; the domain and the system instance stay. `sales-flow` survives the move of the sales integration from one team to another. `team-falcon-flow` must be renamed at the next reorganization, and every alert, access and dashboard with it. The product brand is the commonest trap. `cnx-sap` says which software runs today, while `cnx-orion` says which role the system plays, and the second name survives the [ERP replacement](/case-studies/erp-replacement).

The qualifier rule protects the same thing from the other side. `sales-flow-emea`, `sales-flow-apac` and `sales-flow-amer`, three names for one design, break [N7](#n7--one-name-per-element-everywhere) and triple every alert rule and dashboard; the region is already known from the cluster the flow runs in.

![What may and may not stand in the scope segment](/img/diagrams/464-naming-n2-scope.drawio.png)

## N3 · Words come from the published language

**Level: must.** Objects, actions and events are written with the words of the domain's published language ([A1](/principles/a-separation-of-responsibilities)), never with the tables, transaction codes or field names of a system.

`erp.item.changed` can be read by a logistics developer who has never seen the ERP. A topic named after the ERP's material master table and its change-pointer job would force every consumer to learn the system's vocabulary, which is exactly what the connector exists to hide. The same applies to connector operations, named `cnx.orion.customer.read` and never with a name that repeats the remote function module.

![The connector translates names as well as formats](/img/diagrams/465-naming-n3-published-language.drawio.png)

## N4 · A name lives as long as the component

**Level: should.** A component keeps its name for its whole life. A rename is a governed change in which the new name is declared, both names are served during an announced period, and the old one is retired when nothing uses it, as for a contract version ([B3](/principles/b-contracts-and-data)).

Renaming a topic is a new topic with double publication. Renaming a deployment changes its Kafka user, its access rules and its metrics series, so dashboards break silently unless the alias period is planned. A rename for taste is rarely worth that price; a rename that removes a brand, a team or a lie from a name usually is.

![A rename runs in three steps, like a contract version](/img/diagrams/466-naming-n4-rename.drawio.png)

## N5 · A name is lowercase ASCII and fits the narrowest platform

**Level: must.** Names use lowercase letters, digits and separators only. The separator is the hyphen in resource names (`cnx-orion-sales`) and the dot in topics and routes (`sales.order.created`). A component name fits in 63 characters, the limit of a Kubernetes label value and of a DNS label; in practice, names under 30 characters stay readable in a log line and a dashboard legend.

Uppercase letters, accents, underscores and spaces each break at least one tool of the chain (DNS, Kafka ACL patterns, metric labels, file systems). Choosing the most restrictive common set once removes a class of incidents nobody will connect to naming.

![The common character set is what every tool of the chain accepts](/img/diagrams/467-naming-n5-characters.drawio.png)

## N6 · A name leads to its owner

**Level: must.** Every name of a component or topic resolves, through the catalog, to an owner who answers for it ([A4](/principles/a-separation-of-responsibilities), [F1](/principles/f-governance)). The name itself carries no person or team; the catalog entry does, and it is updated when ownership moves.

In practice the catalog is queried by name. The alert gives `cnx-orion-sales`, and the catalog gives the ERP team and its on-call rotation. A name the catalog does not know is an undeclared component, which [F4](/principles/f-governance) treats as a gap between the declared map and reality.

![From the name in an alert to the team that answers, through the catalog](/img/diagrams/468-naming-n6-owner.drawio.png)

## N7 · One name per element, everywhere

**Level: must.** The same element carries the same name in every place it appears: deployment, repository directory, Kafka user, consumer group prefix, metric and log labels, catalog entry, chain diagram.

Each extra name is a translation table someone must keep in their head. When `cnx-orion-sales` is deployed as `erp-sales-connector`, logs as `ERPSalesAdapter` and holds the Kafka user `svc_erp_01`, an incident starts with ten minutes of matching names. One name also makes [F4](/principles/f-governance) automatic, since the declared map and the observed traffic can be joined on a single key.

![The same name in the repository, the cluster, Kafka, the metrics and the catalog](/img/diagrams/469-naming-n7-one-name.drawio.png)

## Summary of the rules

| ID | Rule | Level | Principles applied |
|---|---|---|---|
| N1 | The name states the role | must | [A1](/principles/a-separation-of-responsibilities), [C1](/principles/c-circulation) |
| N2 | The scope is a domain, a system or a channel | must | [A3](/principles/a-separation-of-responsibilities), [F5](/principles/f-governance) |
| N3 | Words come from the published language | must | [A1](/principles/a-separation-of-responsibilities), [B2](/principles/b-contracts-and-data) |
| N4 | A name lives as long as the component | should | [B3](/principles/b-contracts-and-data) |
| N5 | Lowercase ASCII, fits the narrowest platform | must | [F2](/principles/f-governance) |
| N6 | A name leads to its owner | must | [A4](/principles/a-separation-of-responsibilities), [F1](/principles/f-governance) |
| N7 | One name per element, everywhere | must | [F3](/principles/f-governance), [F4](/principles/f-governance) |

N5 is the only rule a linter checks completely. N1 and N2 are checked by admission policies on the role marker and on the vocabularies of the catalog ([F2](/principles/f-governance)); N3 and N4 stay with the review of the contract or of the change.

## See also

- [Naming entries, business flows and connectors](/naming/entries-flows-and-connectors)
- [Naming Kafka topics, consumer groups and schemas](/naming/ecosystems/kafka-topics-and-consumer-groups)
- [Adapting the naming conventions to an organization](/naming/adapting-naming-to-an-organization)
- [Component boundaries per role](/model/component-boundaries)
