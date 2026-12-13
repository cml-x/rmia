---
title: "Naming SaaS Application Integrations"
sidebar_label: "SaaS applications"
sidebar_position: 7
description: "Names for SaaS systems behind connectors, with system codes by role, one connector per tenant, integration users, inbound notifications and external IDs."
keywords: ["naming conventions", "integration naming", "Kafka topic naming", "Apache Camel route naming", "integration catalog", "integration architecture"]
image: /img/previews/naming.png
---

A SaaS application is a system like any other in the model. It sits behind a connector ([A3](/principles/a-separation-of-responsibilities)), its vocabulary stays inside that connector ([A1](/principles/a-separation-of-responsibilities)), and the rest of the estate sees published-language operations and events. What makes the ecosystem different is the number of names the vendor asks you to create on its side: integration users, connected apps or OAuth clients, custom fields, webhooks, sandboxes. Each of them ends up in an audit log or a vendor support ticket, so each one follows the generic rules.

![Behind the connector of a SaaS application, the names created on the vendor side all repeat the connector name](/img/diagrams/570-saas-overview.drawio.png)

| Element | Pattern | Example (illustrative) |
|---|---|---|
| Role code | The role of the application in the estate, used in topics and contracts | `crm`, `itsm`, `hr` |
| Application code | The name the organization gives the tenant, used in connectors and integration users; the role code when there is none | `nova`, or `crm` |
| Connector | `cnx-<application code>-<object set>`, or the role code when the tenant has no name | `cnx-nova-sales`, `cnx-crm-sales` |
| Integration user, OAuth client, connected app | The connector name, adapted to the vendor's syntax | user `cnx-crm-sales@…`, connected app `cnx-crm-sales` |
| Event received from the vendor | Published as `<system>.<object>.<event>` | `crm.account.changed` |
| External ID field on the vendor side | Named after the source system and its key | `Erp_Customer_Id__c` |
| Environment (sandbox, production) | Never in a component name | Tenant URL and configuration |

## Role code and application code, never the vendor

`crm`, `itsm`, `hr` and `esm` are role codes. The role code says what the application does for the organization, and it names the topics, as in `crm.account.changed`. Connectors carry the application code when the organization named the tenant (`cnx-nova-sales` for the CRM called Nova), and the role code when it did not (`cnx-crm-sales`). Salesforce, ServiceNow or Workday appear in the catalog entry of the system, with the contract and the tenant URL, and nowhere in component or topic names ([N2](/naming/naming-rules#n2--the-scope-is-a-domain-a-system-or-a-channel)).

Why be strict about it? Because SaaS contracts are replaced more often than on-premise systems. A CRM migration that keeps `cnx-crm-sales` and `crm.account.changed` changes one connector and leaves every consumer untouched; a migration away from a connector called `cnx-salesforce` renames a component, its Kafka user, its topics and every dashboard built on them, for no gain.

![The role code names the topics, the application code the connectors; the vendor is an attribute of the system in the catalog](/img/diagrams/571-saas-role-not-vendor.drawio.png)

## Tenants and orgs

A vendor tenant (a Salesforce org, a ServiceNow instance, a Workday tenant) is an instance of the system. The question of [N2](/naming/naming-rules#n2--the-scope-is-a-domain-a-system-or-a-channel) applies unchanged: does the tenant differ from the others? Two orgs with their own data model, their own administrators and their own release calendar are two systems. If the organization named them, their application codes already differ (`nova`, `polaris`); if not, the role code takes the region, `crm-emea` and `crm-amer`. Each has its connectors (`cnx-crm-emea-sales`, `cnx-crm-amer-sales`), and the topics take the role code with the region when the facts differ. One global org in which each country is a division or a record type is one system, reached through `cnx-crm-sales`, with the country carried in the data.

Groups that grew by acquisition often run both cases at once. The catalog then records, for each application code, the tenant it designates; the code is what the estate reads, the tenant identifier is what the vendor's support reads.

![Two distinct orgs are two systems; one global org with divisions is one system](/img/diagrams/572-saas-tenants.drawio.png)

## Integration users, connected apps and API clients

Every SaaS asks for an identity on its side, be it an integration user, a connected app or an OAuth client, sometimes an API key. Name it after the connector that uses it ([N7](/naming/naming-rules#n7--one-name-per-element-everywhere)). When the vendor's audit trail shows that `cnx-crm-sales` updated an account at 02:14, the on-call engineer knows which component to open, and the catalog gives the owner.

Each connector gets its own identity. A shared "integration" user used by five connectors makes the vendor's audit log useless and turns one leaked secret into access for all five; it also makes per-connector quotas impossible to enforce.

Vendor syntax sometimes forces an adaptation. Salesforce usernames have the form of an e-mail address and must be unique across all orgs, so `cnx-crm-sales@int.example.com` is a reasonable mapping. Workday calls these accounts integration system users and ServiceNow uses ordinary user records flagged for web service access only. The rule stays the same everywhere, and the part before the vendor's mandatory suffix is the connector name.

![One identity per connector on the vendor side, named after the connector](/img/diagrams/573-saas-identities.drawio.png)

## Notifications received from the vendor

With webhooks, Salesforce platform events or outbound messages, and ServiceNow business rules calling out, SaaS applications push changes rather than being polled. Receiving them belongs to the connector (Q7 in [Limits, trade-offs and open questions](/model/limits-and-open-questions)), and so does their name on the vendor side. The webhook subscription or outbound message is named after the connector and the object (`cnx-crm-sales account`), and its endpoint path follows the connector's operation names.

What leaves the connector is a published-language event on a topic named like any other system fact, such as `crm.account.changed` or `itsm.incident.resolved`. The vendor's event name (`AccountChangeEvent`, a custom platform event `Order_Shipped__e`) stays inside the connector. A consumer subscribing to `crm.account.changed` should never need to know which vendor mechanism produced it.

![A vendor notification is received by the connector and published under the system's name](/img/diagrams/574-saas-notifications.drawio.png)

## Custom fields and objects created for integration

Integration often needs fields on the vendor side, for example the ERP customer number on the CRM account or a status written back by a flow. Two conventions keep them readable.

- **External IDs carry the source system and its key.** `Erp_Customer_Id__c` (Salesforce adds `__c` to every custom field) says which system owns the value and which identifier it holds. An upsert keyed on it is idempotent, which [E1](/principles/e-reliability) asks for.
- **Fields written by integration carry an agreed prefix**, recorded in the catalog. `Int_Last_Sync__c` is illustrative. An administrator who sees the prefix knows that changing the field breaks a contract, and asks the connector's owner first.

Vendor namespaces (a managed package prefix, a ServiceNow scope such as `x_acme_integration`) can play that role when the integration is packaged; the catalog then records the namespace with the connector that owns it.

![External ID fields name the source system; integration fields carry an agreed prefix](/img/diagrams/575-saas-custom-fields.drawio.png)

## Sandboxes and environments

SaaS vendors provide environments of their own, such as Salesforce sandboxes, ServiceNow sub-production instances and Workday implementation tenants. They are environments of the same system, and the environment never enters a component name ([N2](/naming/naming-rules#n2--the-scope-is-a-domain-a-system-or-a-channel)). `cnx-crm-sales` in test points to the sandbox, in production to the production org; the tenant URL and the credentials live in the configuration of each environment.

One trap is worth knowing. When a Salesforce sandbox is created from production, user names get the sandbox name appended (`cnx-crm-sales@int.example.com.uat`), and that is expected, since the identity is the same connector, in another environment.

![The same connector name in every environment; the tenant changes with the configuration](/img/diagrams/576-saas-environments.drawio.png)

## Quotas

Most SaaS APIs meter calls per tenant over a rolling window (Salesforce counts API requests per org per 24 hours). One identity per connector makes that budget divisible. The platform can give `cnx-crm-sales` and `cnx-crm-service` each a share, alert on the one that runs ahead, and the vendor's usage report already shows consumption by connector name. With a shared integration user, the day the limit is reached nobody can tell which chain consumed it.

![The tenant's API budget, split by connector](/img/diagrams/577-saas-quotas.drawio.png)

## Regional tenants and data residency

A group bound by data-residency rules may run one tenant per region (an EU org hosted in the EU, a US org in the US). These are distinct systems by the rule above, coded `crm-eu` and `crm-us` when the tenants have no names of their own; the region stays on the role code of the topics because the data itself differs. Their topics follow, with `crm-eu.account.changed` on the EU cluster and `crm-us.account.changed` on the US one. Where a group-level view is allowed, a group flow consumes both and publishes its own fact (`customer.account.consolidated`, illustrative) under the domain's name, with the residency constraint recorded in the catalog for each topic.

![Regional tenants are distinct systems; the group view is a flow's own fact](/img/diagrams/578-saas-regional.drawio.png)

## Names that point to a problem

| Name seen | What it suggests | What to do |
|---|---|---|
| `cnx-salesforce`, `servicenow.incident.updated` | The vendor is in the estate's vocabulary | Application code or role code for the connector (`cnx-nova-sales`, `cnx-crm-sales`), role code for the topic (`itsm.incident.updated`) |
| One user `integration@…` for every connector | No audit per connector, one secret for all | One identity per connector |
| `Sync_Field_2__c` | Nobody knows which contract writes it | External ID named after its source, prefix for integration fields |
| `cnx-crm-sandbox` | An environment in a component name | Same connector, other configuration |
| `AccountChangeEvent` as a topic | The vendor's event model leaks to consumers | Publish `crm.account.changed` in the published language |

## See also

- [Naming rules for integration components](/naming/naming-rules)
- [Naming entries, business flows and connectors](/naming/entries-flows-and-connectors)
- [Naming Kafka topics, consumer groups and schemas](/naming/ecosystems/kafka-topics-and-consumer-groups)
- [Change capture at the connector](/patterns/change-capture-at-the-connector)
- [Single access to a core system](/patterns/single-access-to-a-core-system)
