---
title: Replacing the ERP
sidebar_position: 9
description: "Why replacing the ERP in an estate built on the model touches only its connectors, and why meaning, migration and old accesses stay hard."
keywords: ["integration case study", "ERP integration", "EDI integration", "integration architecture"]
image: /img/previews/case-studies.png
---

The organization moves to a new ERP. Where the estate follows the model, three connectors (`cnx-erp-sales`, `cnx-erp-stock`, `cnx-erp-finance`) are rewritten and everything else stays put. Business flows, entries and consumers of events do not change. It is the project in which years of discipline pay for themselves.

:::note[Reference scenario]
This case is one of the reference scenarios of the model.
:::

## The situation

Support for the ERP is ending, and its successor arrives with another data model, other interfaces and another way of publishing its changes, while dozens of integration chains (web orders, billing, prices, EDI orders, the item master) still depend on the old one.

## What it would cost without the model

| Estate | What the replacement touches |
|---|---|
| Direct links between systems | Every link that reads or writes the ERP, each in its own way, many of them undocumented |
| Layers without single access | Every component that calls the ERP directly, found by searching code and network logs |
| Estate built on the model | The connectors of the ERP, and nothing else |

Why such a gap between the rows? Three principles, applied for years before anyone spoke of replacement, make the difference. One access point per object of the ERP ([A3](/principles/a-separation-of-responsibilities)) means only the connectors know it, a rule that holds during the switch as well. Translation kept apart from decision ([A1](/principles/a-separation-of-responsibilities)) means no business rule lives in them. And since consumers depend on contracts only ([B1](/principles/b-contracts-and-data)), a contract that holds is a consumer that does not move.

![What the replacement of the ERP touches in three kinds of estate](/img/diagrams/334-replacement-cost.drawio.png)

## What changes, what does not

![The ERP connectors are rewritten behind unchanged contracts and switched domain by domain to the new ERP](/img/diagrams/27-erp-replacement.drawio.png)

| Element | Changes | Why |
|---|---|---|
| `cnx-erp-sales`, `cnx-erp-stock`, `cnx-erp-finance` | Rewritten | They speak to the new ERP |
| Their contracts (operations, streams, schemas) | Kept | They are expressed in the published language, never in the format of the ERP |
| Business flows | No | They never knew the format of the ERP |
| Entries | No | They translate external formats into published languages |
| Consumers of events | No | They read the same streams in the same language |
| Change capture | Rewritten inside the connectors | The new ERP publishes its changes differently |

## Walking through the replacement

![The replacement in five stages, from the catalog to the checks](/img/diagrams/335-replacement-stages.drawio.png)

**Knowing who depends on what.** The catalog already knows, operation by operation and stream by stream; its list scopes the non-regression tests and names the owners to inform.

**Rewriting behind the contracts.** Each connector learns to speak to the new ERP while exposing the same operations and publishing the same streams. Contract tests, written from what each consumer expects, run against the new version, and a test that breaks reveals an incompatibility before anyone in production feels it ([lifecycle of components and contracts](/model/lifecycle-of-components-and-contracts)).

**Switching.** Stock, then sales, then finance, and never an old and a new connector serving one object at once.

**Checking.** During the switch, the reconciliations already in place for the critical copies (prices, items) run with tighter thresholds, and any gap they find means the new connector does not publish what the old one did.

![Each domain is switched in turn, and each object keeps one access point](/img/diagrams/336-replacement-switch.drawio.png)

![Contract tests written by the consumers judge the rewritten connector](/img/diagrams/337-replacement-contract-tests.drawio.png)

## Where it is still hard

- **Meaning, not only form.** A field with the same name may mean something slightly different in the new ERP, such as an amount that includes tax where it used to exclude it. Contract tests check form; a change of meaning needs explicit tests of values. This is Q9 of [the open questions](/model/limits-and-open-questions).
- **Data migration.** Moving the history of the old ERP to the new one is a project of its own, outside the integration model.
- **Historical direct accesses.** Any direct access that was never moved behind a connector must be found and rewritten. The inventory of historical accesses ([single access point to a core system](/patterns/single-access-to-a-core-system)) is what makes them known in advance.

![Three things the model does not make easy](/img/diagrams/338-replacement-still-hard.drawio.png)

## Governance applied

- Flows, entries and consumers of events do not change, and their owners are informed, not involved in the development.
- The catalog states precisely who depends on each operation and each stream, which sets the scope of non-regression testing.
- Each connector is switched as a new major internal version with the same contract.

![Who is involved in the replacement, and who is only informed](/img/diagrams/339-replacement-governance.drawio.png)

## Principles at work

| Principle | Where |
|---|---|
| [A1](/principles/a-separation-of-responsibilities) | Flows hold no ERP format, so they do not change |
| [A3](/principles/a-separation-of-responsibilities) | The ERP is reached through its connectors only, so only they change |
| [B1, B3](/principles/b-contracts-and-data) | Contracts are kept; contract tests prove it |
| [E6](/principles/e-reliability) | Reconciliations watch the switch |
| [F1, F4](/principles/f-governance) | The catalog gives the dependencies; the observed map shows forgotten accesses |

## See also

- [Lifecycle of components and contracts](/model/lifecycle-of-components-and-contracts)
- [Component boundaries per role](/model/component-boundaries)
- [Single access point to a core system](/patterns/single-access-to-a-core-system)
