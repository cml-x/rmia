---
title: "Adapting the Naming Conventions to an Organization"
sidebar_label: "Adapting the conventions"
sidebar_position: 6
description: "What the model fixes in names and what each organization sets for entities and countries, several instances of a system, mergers, partners and legacy names."
keywords: ["naming conventions", "integration naming", "Kafka topic naming", "Apache Camel route naming", "integration catalog", "integration architecture"]
image: /img/previews/naming.png
---

No two integration estates look alike. A retailer with one ERP and a web shop, a group of twelve companies in eight countries and a company halfway through absorbing a competitor each need names that stay readable in their own situation. The conventions of this section were written for that range, and they separate what never varies from what each organization decides.

![The model fixes the grammar of names; the organization fills in the vocabularies](/img/diagrams/493-naming-fixed-and-local.drawio.png)

## What the model fixes, what the organization sets

| Fixed by the model | Set by each organization |
|---|---|
| Every name shows its role, through a marker taken from a closed list | The words of that list, which are `-api`, `-gateway`, `-mcp` or `-entry` for entries, by ecosystem, then `cnx-` and `-flow` unless the organization already has its own |
| Systems carry two codes, the instance's in what is bound to it and the role's in what others consume | The application codes, taken from the portfolio or the CMDB, and the role codes |
| Vocabularies are closed and owned in the catalog | The domain, channel and partner vocabularies |
| Segments come in the order role, scope, object, action or event | The length of codes, within the limits of [N5](/naming/naming-rules#n5--a-name-is-lowercase-ascii-and-fits-the-narrowest-platform) |
| The separators, a hyphen in resource names and a dot in topics and routes | Whether and where an entity or country qualifier appears |
| No environment, team, product, version or project in a name | The format of chain codes and their prefixes |
| One name per element everywhere | The verbs added to the published language |
| Topic suffixes `.requested`, `.ready`, `.failed`, `.v<n>`, `.dlq` | The layout of repositories, per domain or per component |

The left column is what lets a reader move from one estate to another, a consultant from one client to the next, or a tool from one team's components to another's. The right column is where an organization's history and structure are allowed to show.

## Several entities and countries

A group with several legal entities usually shares some domains (finance consolidation, the item master) and keeps others per entity (local sales, local invoicing). The entity qualifier then goes where the difference actually lies, and nowhere else.

When each entity runs its own instance of a system, the instances already have their own application codes, `vega` in France and `helios` in Germany, giving `cnx-vega-sales` and `cnx-helios-sales`; their topics take the role code with the entity, `erp-fr.item.changed`, because the facts differ. When an entity has its own process for a domain, it belongs to the flow, as in `sales-fr-flow`. A shared domain carries no qualifier at all. `catalog-flow` serves every entity, and the entity is a field of the published language (`entity: "FR"`), never a segment of the name.

The mistake to avoid is qualifying everything by habit. `cnx-fr-wms` for the only warehouse system of the group, used by every country, announces a second instance that does not exist.

![The entity qualifier goes on the system instance or on the local process, and nowhere else](/img/diagrams/494-naming-entities.drawio.png)

## Five organization archetypes, case by case

The same conventions produce different name sets in different organizations. Five archetypes cover most of what we meet, and many groups are a mix of two of them, one per region or per business line. For each, the table says what goes in names, what goes in labels and configuration, and why.

![Five archetypes of organization, from one country to regional hubs](/img/diagrams/500-naming-archetypes.drawio.png)

### A company in one country

One legal entity, one ERP, one web shop, a few dozen partners. Names need no qualifier at all, and adding one "for later" only makes them longer.

| Element | Name | In labels or configuration |
|---|---|---|
| Connector | `cnx-orion-sales` | `system: orion`, `role: erp` |
| Flow | `sales-flow`, `sales-returns-flow` | `domain: sales` |
| Topic | `sales.order.created` | Retention, partitions |
| Chain | `SAL-012` | Owner, criticality |

If the company opens a second country later, the qualifier arrives with the first thing that actually differs, usually a second ERP instance or a local regulation.

![A single-country estate needs no qualifier](/img/diagrams/501-naming-archetype-single.drawio.png)

### A multinational with one global ERP

Twenty countries, one ERP instance where each country is a company code, regional web shops on one platform. The system is one, so its names are one; the country is data.

| Element | Name | In labels or configuration |
|---|---|---|
| Connector | `cnx-orion-sales` | Company codes it serves, in configuration |
| Topic | `erp.invoice.issued` | Company code in the key and a header |
| Flow | `sales-flow` | Country rules as data (tax, payment terms) |
| Country regulation | `billing-einvoicing-fr-flow` | `country: fr` label |
| Clusters | `integration-emea-prod` | Region |

Why so few qualifiers? Because consumers filter on the company code anyway, and because a per-country connector would split the single access to the ERP that [A3](/principles/a-separation-of-responsibilities) asks for.

![With one global ERP, the country travels in the data](/img/diagrams/502-naming-archetype-global-erp.drawio.png)

### A group of subsidiaries with their own systems

Acquisitions have left each subsidiary with its own ERP and its own team; the group shares a platform and a few domains (consolidation, item master). Here the qualifier is everywhere a system differs.

| Element | Name | In labels or configuration |
|---|---|---|
| Connectors | `cnx-vega-sales`, `cnx-kepler-sales` | `entity: fr`, `entity: acq` |
| Topics of each ERP | `erp-fr.invoice.issued`, `erp-acq.invoice.issued` | Owner per subsidiary |
| Group flow | `consolidation-flow` | Reads every entity's topics by prefix |
| Local flow | `sales-fr-flow` | Owned by the subsidiary |
| Namespaces | `system-orion-fr`, `sales-fr-flows` | Access rights of the subsidiary |
| Chains | `FR-SAL-012` local, `FIN-002` group | Entity attribute in the catalog |

The published language of shared domains stays one, since consolidation reads `invoice.issued` facts with the same schema from every entity, whatever ERP produced them.

![Where subsidiaries have their own systems, the qualifier follows each system](/img/diagrams/503-naming-archetype-subsidiaries.drawio.png)

### A conglomerate with several business lines

A group runs retail stores, a wholesale business and a services company, each with its own management and, often, its own systems. Business lines behave like subsidiaries when their systems and processes differ, and like data when they share them.

| Element | Name | In labels or configuration |
|---|---|---|
| Separate processes | `sales-retail-flow`, `sales-wholesale-flow` | `business-line` label |
| Shared process | `catalog-flow` | Business line as a field |
| Business line's own system | `cnx-pos-retail`, with role code `pos` qualified by the line, if the system has no name of its own | Owner of the line |
| Domain vocabulary | `sales-retail` registered as a domain code | Group architecture approves it |

Where a business line is also a separate legal entity, use one qualifier and not two. It is the business line code when the group manages by line, and the entity code when it manages by legal entity. A name such as `sales-retail-fr-flow` is possible but rare, and usually means that the retail French process really is unique.

![Across business lines, separate processes get names and shared ones get fields](/img/diagrams/504-naming-archetype-business-lines.drawio.png)

### Regional hubs with data-residency constraints

A group runs three regional hubs (EMEA, APAC, Americas), each with its clusters, its regional ERP instance and its rules on where personal data may be stored. A group cluster receives the facts shared worldwide.

| Element | Name | In labels or configuration |
|---|---|---|
| Regional ERP instances | Application codes per instance, `orion` and `lyra`; connectors `cnx-orion-sales`, `cnx-lyra-sales`; topics `erp-emea.item.changed`, `erp-apac.item.changed` when the facts differ | `region` label |
| Same flow in each hub | `sales-flow` | Regional cluster, `region` label |
| Topics produced in each hub | `sales.order.created` | The cluster |
| Topic produced in one hub, mirrored to the group cluster | Same name (identity policy) | Origin cluster in the catalog |
| Topic produced in every hub, mirrored to the group cluster | `emea.sales.order.created`, `apac.sales.order.created` | The region alias, from the region vocabulary |
| Personal data kept in region | `crm.customer.changed`, not mirrored | Residency rule in the catalog |
| Clusters | `integration-emea-prod`, `integration-group-prod` | |

Region codes appear in names only where a system instance is regional, or where mirroring every hub into the group cluster needs the alias to keep their producers apart. Residency is a property of a topic and of a replication rule, enforced by the platform and audited from the catalog; putting it in names would not stop a misconfigured mirror.

![Regional hubs with regional systems, the same flows and mirrored topics](/img/diagrams/505-naming-archetype-regional-hubs.drawio.png)

## Mergers and several instances of the same software

After an acquisition, two ERPs often run side by side for years. Each keeps its own application code (`orion` for the group's, `kepler` for the acquired company's), and each its own connectors, `cnx-orion-sales` and `cnx-kepler-sales`. Where their facts differ, their topics take the role code with the entity qualifier, which gives `erp.invoice.issued` and `erp-acq.invoice.issued`. The published language of the domain stays one. `sales.order.created` is the same fact whichever ERP holds the order, and flows consume it without knowing which connector published the underlying data.

The temptation is to name the acquired system after its brand ("cnx-navision") because everyone calls it that. The brand will survive in conversations; in names it breaks [N2](/naming/naming-rules#n2--the-scope-is-a-domain-a-system-or-a-channel) and, the day the system is migrated onto the group's ERP, leaves a component whose name describes a system that no longer exists.

![Two ERP instances, two application codes, one published language](/img/diagrams/495-naming-merger.drawio.png)

## SaaS systems and hundreds of partners

A SaaS application is a system like any other. Its topics take the role code (`crm`, `hr`, `eshop`); its connectors take the application code if the organization gave the tenant a name, and the role code otherwise. The vendor's name changes at the next tender; the role stays.

Partners are numerous and come and go. A partner reached through a shared channel (EDI, the partner API) is a profile of the entry and adds no name to the estate. Only a partner with a connector of its own (its API, its file server, its specific protocol) gets a code in the partner vocabulary and a connector `cnx-<partner>`. With hundreds of partners, the partner vocabulary is best keyed on a stable identifier the business already uses (a supplier number, a carrier code) rather than on the commercial name, which changes with acquisitions and rebranding.

![Most partners are profiles of an entry; few get a connector of their own](/img/diagrams/496-naming-partners.drawio.png)

## Legacy names and existing inventories

An estate never starts from nothing. Components named `SAP_IDOC_ORDERS_IN`, topics named `ORDERS_TOPIC_PROD` and interfaces coded `IF-0042` all run and are monitored, and people know them.

Renaming everything at once would cost more than it brings, and would break dashboards, alerts and access rules on the same night. Names move with the changes that touch them:

1. the vocabularies are declared first, in the catalog, so that new components follow the conventions from the first day;
2. each existing component gets a catalog entry under its current name, with the target name recorded beside it;
3. a component is renamed when a change touches it anyway, with an alias period for its topics and accesses ([N4](/naming/naming-rules#n4--a-name-lives-as-long-as-the-component));
4. legacy interface codes are mapped to chain codes ([Codification of integration chains](/naming/codification-of-integration-chains)) and stay searchable.

Progress is measured as the share of components under their target name, reported with the catalog. An estate where most names follow the conventions is already far easier to run than one where none does.

![Legacy names move to the conventions with the changes that touch them](/img/diagrams/497-naming-migration.drawio.png)

## Local languages and English codes

Codes in names are written in English in most estates, because tools, libraries and external partners do, and because a mixed name (`flow.ventes.order.create`) is worse than either language alone. An organization that works in another language can choose its own codes, provided the choice is made once for the whole estate and recorded in the vocabularies.

The published language itself is often bilingual in practice, with field names in English, and labels and documentation in the language of the business. Names follow the field names.

![One language for codes across the estate, recorded in the vocabularies](/img/diagrams/498-naming-language.drawio.png)

## Adoption checklist

| Step | Done when |
|---|---|
| Domain, system, channel and partner vocabularies declared | Each list is in the catalog with an owner |
| Entity qualifier policy decided | The catalog says where a qualifier goes and gives one example per case |
| Chain code format decided | Prefixes per domain are in the domain vocabulary |
| Linter for [N5](/naming/naming-rules#n5--a-name-is-lowercase-ascii-and-fits-the-narrowest-platform) in the pipelines | A name with uppercase letters or underscores fails the build |
| Admission policy on role markers and vocabularies | A deployment with an unknown domain, application code or role marker is refused |
| Legacy components entered in the catalog with their target names | The share of names under convention is reported |
| Rename procedure with alias period written | A first rename has gone through it |

![The order in which conventions are adopted, from vocabularies to policies](/img/diagrams/499-naming-adoption.drawio.png)

## See also

- [Naming rules for integration components](/naming/naming-rules)
- [Codification of integration chains](/naming/codification-of-integration-chains)
- [ERP replacement](/case-studies/erp-replacement)
- [Scope and assumptions](/model/scope-and-assumptions)
