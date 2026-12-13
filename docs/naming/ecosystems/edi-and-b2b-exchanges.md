---
title: "Naming EDI and B2B Exchanges"
sidebar_label: "EDI and B2B"
sidebar_position: 3
description: "Partner codes, partner profiles, EDIFACT and X12 message types, AS2 identifiers, folders and file names of B2B exchanges, mapped to the names of the model."
keywords: ["naming conventions", "integration naming", "Kafka topic naming", "Apache Camel route naming", "integration catalog", "integration architecture"]
image: /img/previews/naming.png
---

EDI brings names of its own, older than any integration platform and fixed by standards and by partners, among them message types such as ORDERS or 850, interchange references, AS2 identifiers and GLNs. They cannot be renamed, and they should not leak into the rest of the estate either. So the convention draws a line. Standard names are kept as they are on the partner side of `edi-gateway` and of the partner's connector; past that line, the estate speaks its published language and names things with the rules of [N1 to N7](/naming/naming-rules).

![Standard EDI names stay on the partner side; the estate names what crosses the entry](/img/diagrams/516-edi-overview.drawio.png)

| Element | Pattern | Example |
|---|---|---|
| Partner code | entry of the partner vocabulary | `distributor`, `carrier-north` |
| Partner profile | partner code, inside the entry | `edi-gateway` profile `distributor` |
| Incoming entry | `<channel>-gateway`, the catalog's marker for file and EDI listeners | `edi-gateway`, `b2b-gateway` |
| Outgoing connector | `cnx-<partner>` or `cnx-<network>` | `cnx-distributor`, `cnx-b2b-network` |
| Message type | as the standard names it | `ORDERS`, `ORDRSP`, `850`, `855` |
| Event after the entry | `<channel>.<object>.<event>` | `edi.orders.received` |
| Folder | `/<partner>/<direction>/<message type>/` | `/distributor/in/ORDERS/` |
| File | `<partner>_<message type>_<timestamp>_<sequence>.<ext>` | `distributor_ORDERS_20261204T0812Z_000417.edi` |

EDI teams call the component that receives interchanges a gateway, whatever the transport (SFTP, FTPS, AS2, OFTP2, a VAN mailbox), and the catalog uses their word as the entry marker of this ecosystem ([N1](/naming/naming-rules#n1--the-name-states-the-role)). It still plays the role of an entry, which translates the standard into the published language and makes no business decision. An organization that names its EDI channel `b2b` writes `b2b-gateway`; when the same partners also call an HTTP API, `b2b-api` stands beside it, one entry per format.

## Partner codes

Each trading partner gets one code in the partner vocabulary of the catalog, in the same lowercase ASCII as every other code ([N5](/naming/naming-rules#n5--a-name-is-lowercase-ascii-and-fits-the-narrowest-platform)). What the code names is the business relationship, as in `distributor` or `carrier-north`. It is what appears in profiles, folders, file names, connector names and dashboards. The identifiers that standards and networks require (a GLN, a DUNS number, the partner's AS2 identifier, its EDI interchange identifier with its qualifier) are attributes of the partner in the catalog. They are long, numeric and sometimes several per partner; a GLN in a folder name or a connector name would be unreadable at 3 a.m. and wrong on the day the partner adds a second location. In the catalog, the code maps to all of them, and the entry's profile uses the mapping to recognise an incoming interchange.

What if a partner is a group with several subsidiaries trading separately? Each trading relationship gets its code (`distributor-fr`, `distributor-de`) when contracts, message variants or contacts differ; one code with several identifiers when they do not.

![One partner code, and the identifiers the standards require kept as its attributes](/img/diagrams/517-edi-partner-codes.drawio.png)

## Partner profiles, entries and connectors

A new partner on an existing channel is a profile of the entry, never a new entry ([Naming entries, business flows and connectors](/naming/entries-flows-and-connectors)). The profile `distributor` inside `edi-gateway` holds the partner's identifiers, its message variants, its completion method (marker file or read lock), its quota and its schedule. An estate with 300 partners has one `edi-gateway` with 300 profiles, and one mapping per message type and variant.

Outgoing messages leave through a connector, because the partner, seen from the estate, is a system that receives ([Partner in and out](/patterns/partner-in-and-out)). The connector takes the partner code when it is specific to one partner (`cnx-distributor`, which speaks that partner's API or file server), and the name of the network when many partners are reached through a B2B provider or a VAN (`cnx-b2b-network`, the partner being a routing attribute of each message).

![A partner is a profile of the entry on the way in, and a connector or a network on the way out](/img/diagrams/518-edi-profiles-and-connectors.drawio.png)

## Message types and the events they become

Message types keep the names of their standard: EDIFACT `ORDERS`, `ORDRSP`, `DESADV`, `INVOIC`; X12 `850`, `855`, `856`, `810`. They appear in profiles, folder names, file names and mappings, exactly as partners and EDI tools write them, in uppercase for EDIFACT. Translating `ORDERS` into `orders` in a folder name would make every partner support ticket a small translation exercise.

Inside the estate, the entry publishes in the published language, and the event is named like any other ([Naming Kafka topics, consumer groups and schemas](/naming/ecosystems/kafka-topics-and-consumer-groups)). The channel is the source, because the fact that a file arrived is the entry's. `edi.orders.received` carries the reference of an ORDERS interchange as well as an 850 from an American customer. Partners using two standards for the same business document lead to one event, never two.

| EDIFACT | X12 | Direction | Name in the estate |
|---|---|---|---|
| `ORDERS` | `850` | In | event `edi.orders.received` |
| `ORDRSP` | `855` | Out | operation `order-response.send` of the partner's connector |
| `DESADV` | `856` | Out or in | operation `despatch-advice.send`, or event `edi.despatch-advices.received` |
| `INVOIC` | `810` | Out or in | operation `invoice.send`, or event `edi.invoices.received` |

The names of the last two rows are illustrative. Each follows the pattern, and a domain that introduces them records the exact object name in its published language.

![EDIFACT and X12 names map to one event or one operation of the estate](/img/diagrams/519-edi-message-types.drawio.png)

## Folders, file names and references

On a file server or an SFTP drop, folders follow `/<partner>/<direction>/<message type>/`, with `in` and `out` as the only two directions, for example `/distributor/in/ORDERS/` and `/distributor/out/ORDRSP/`. A partner sees only its own tree, which matches the access rule of the server.

Files written by the estate are named `<partner>_<message type>_<timestamp>_<sequence>.<ext>`, as in `distributor_ORDRSP_20261204T0815Z_000418.edi`. Timestamps are UTC in ISO 8601 basic form, so that names sort in time order in any listing, and the sequence is the interchange control reference of the file, zero-padded. Files received keep the partner's name, whatever it is; the estate never relies on an incoming name, since the same file can come back as `orders-0412-retry.edi` ([File ingestion by reference](/patterns/file-ingestion-by-reference)). Its fingerprint identifies it.

Interchange control references (UNB of EDIFACT, ISA of X12) are numbers, generated per partner and per direction, and logged with the chain identifier. They are references for the partner, used in its support calls; the catalog and the logs carry them beside the estate's names.

![A partner's tree of folders, and the parts of a file name written by the estate](/img/diagrams/520-edi-folders-and-files.drawio.png)

## Over AS2 and B2B networks

AS2 brings two more names per relationship, the AS2 identifier of the estate and that of the partner. The estate's own identifier is chosen once per legal sender (the group, or each subsidiary that trades in its own name), and the partner's identifier is an attribute of the partner. Neither appears in the names of components. Through a B2B network, the network's mailbox identifiers play the same part. Whatever the provider's product is called, the connector is `cnx-b2b-network` ([N2](/naming/naming-rules#n2--the-scope-is-a-domain-a-system-or-a-channel)); changing provider then changes a configuration and a contract, while names stay.

## Regions, subsidiaries and e-invoicing

Large groups often run an EDI hub per region, with partners attached to the hub closest to them or required by local rules. On every hub the entry stays `edi-gateway`; the hub is the deployment, recorded in the catalog and in labels. Partner codes are group-wide, so that a partner trading with two regions is recognised as one relationship.

A subsidiary trading in its own name has its own AS2 identifier and interchange identifiers, held in the profile. It gets its own entry only when its channel differs, for example a subsidiary whose partners send a national EDI standard that no other part of the group receives.

Country e-invoicing schemes are a case of their own. Italy routes B2B invoices through the national exchange system (the SdI), and France moves to mandatory electronic invoicing through certified platforms. These are separate channels with their own formats, identifiers and legal rules, and they change for reasons of their own. Under [N2](/naming/naming-rules#n2--the-scope-is-a-domain-a-system-or-a-channel), the process that differs gets the qualifier. That gives `billing-einvoicing-it-flow` and `billing-einvoicing-fr-flow`, a connector per platform (`cnx-sdi`, `cnx-einvoicing-fr`), and events such as `billing.einvoice.accepted` whose payload carries the country.

| Situation | Names | Where the region or entity is |
|---|---|---|
| Regional EDI hubs | `edi-gateway` on each hub | Deployment, labels, catalog |
| Partner trading with two regions | one code `distributor` | Partner attributes per region |
| Subsidiary trading in its own name | `edi-gateway`, profile per relationship | AS2 and interchange identifiers of the subsidiary |
| Italian e-invoicing | `billing-einvoicing-it-flow`, `cnx-sdi` | Domain and application codes |
| French e-invoicing | `billing-einvoicing-fr-flow`, `cnx-einvoicing-fr` | Domain and application codes |

![Regional hubs keep the names; a national e-invoicing scheme gets its own flow and connector](/img/diagrams/521-edi-regional-einvoicing.drawio.png)

## Names that point to a problem

| Name seen | What it usually means | What to do |
|---|---|---|
| `edi-distributor-gateway` | One entry per partner, with its own mapping | A profile `distributor` in `edi-gateway` ([A2](/principles/a-separation-of-responsibilities)) |
| `/5412345000013/in/` | A GLN used as a folder name | The partner code; the GLN as an attribute |
| `orders_final_v2.edi` written by the estate | No partner, no time, no sequence | `<partner>_<message type>_<timestamp>_<sequence>.<ext>` |
| `edi.orders850.received` | The standard's code leaking into the estate | `edi.orders.received` for every standard |
| `cnx-provider-van` | The provider's product name | `cnx-b2b-network` |
| `einvoice-flow` serving three countries with three formats | Three processes hidden behind one name | One flow per scheme that differs |

## See also

- [EDI orders from a distributor](/case-studies/edi-orders-from-a-distributor)
- [Partner in and out](/patterns/partner-in-and-out)
- [Onboarding a new carrier](/case-studies/onboarding-a-carrier)
- [Naming file transfers and batch runs](/naming/ecosystems/files-and-batch-transfers)
