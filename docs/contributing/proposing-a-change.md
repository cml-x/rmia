---
title: Proposing a Change to the Model
sidebar_position: 2
description: "How to propose a change to a principle, pattern, case study or field note, the evidence a change needs, and how the maintainers decide."
keywords: ["integration architecture", "open reference model", "contributing"]
image: /img/previews/contributing.png
---

RMIA is maintained in the open. Anyone can propose a change, whether a correction, a new pattern, a case study, a field note, or a change to a principle. This page explains what each kind of change needs, how it is discussed and who decides.

![A proposed change goes from a case to a decision](/img/diagrams/41-change-process.drawio.png)

## Kinds of change

| Change | Where it goes | What a reviewer expects |
|---|---|---|
| A small correction | Any page | Nothing more than the correction, be it a typo, a broken link or a clearer sentence |
| A new hard case or clarification on a principle | `docs/principles/` | The identifier, the case, and why the current text does not settle it |
| A change of level or the withdrawal of a principle | `docs/principles/` | Cases showing that respecting the principle costs more than it protects, or that it is regularly bypassed |
| A new integration pattern | `docs/patterns/` | Context, forces, solution, the principles applied, the consequences, an example |
| A case study | `docs/case-studies/` | A real situation with names removed, the chain step by step, the design decisions, the governance applied |
| A field note | `docs/field-notes/` | The [field note template](/field-notes/how-to-write-a-field-note) |
| A change to the reference implementation | `docs/reference-implementation/` | The principle the mechanism realizes, and why the new mechanism realizes it better |

![Each kind of change has its place in the repository](/img/diagrams/345-change-destinations.drawio.png)

## The process

1. **Open an issue** that names the page and, for a principle, its identifier (A3, C2). Small corrections can skip the issue.
2. **Describe the case.** A principle is revised when cases show that respecting it costs more than it protects, or that it is regularly bypassed by derogation. An opinion without a case is a discussion; it is welcome as an issue, and it does not change a principle on its own.
3. **Discuss.** Maintainers and contributors look at the evidence and at the alternatives, which may be a clarification, a new hard case, a pattern, or a change to the principle itself.
4. **Open a pull request** that refers to the issue.
5. **Maintainers decide.** They merge the pull request or close it, with the reason in both cases.

## Evidence

What counts as evidence depends on what the change claims.

| Claim | Evidence expected |
|---|---|
| A principle costs more than it protects | Measured costs (delivery time, latency, incidents) on real chains, compared with what the principle prevented |
| A principle is regularly bypassed | Derogations from registers, with their reasons; field notes |
| A pattern is missing | Several organizations solving the same problem the same way, outside what existing patterns describe |
| An open question can be closed | Cases where the answer is clear, and none where it fails |

The register of derogations ([F6](/principles/f-governance)) of an organization that applies the model is one of the best sources, because a principle that collects the same derogation again and again is either wrong or missing a pattern.

![What a change claims decides the evidence it needs](/img/diagrams/346-change-evidence.drawio.png)

## Stability of identifiers

The identifier of a principle never changes and is never reused. Articles, audits and internal standards cite "C1" or "E4", and those citations must stay valid for years.

- A principle that is reworded keeps its identifier.
- A principle that is withdrawn keeps its identifier with the mention "withdrawn", the date and the reason.
- A new principle gets the next free identifier of its family.

![An identifier is never changed and never reused](/img/diagrams/347-change-identifiers.drawio.png)

## Decisions

Maintainers at Camel eXchange merge the changes. A change to the level of a principle (must, should, may), or the withdrawal of a principle, stays open for comments for at least two weeks before it is merged. Every merged change to a principle is recorded in the history of the repository, with the issue that motivated it.

![A change of level stays open for comments before it is merged](/img/diagrams/348-change-two-weeks.drawio.png)

## License of contributions

By contributing, you agree that your contribution is published under CC BY 4.0, like the rest of the content. The RMIA Platform and Yam marks are not covered by that license.

## See also

- [How to write a field note](/field-notes/how-to-write-a-field-note)
- [Writing and diagram style](/contributing/writing-and-diagram-style)
- [Limits, trade-offs and open questions](/model/limits-and-open-questions)
