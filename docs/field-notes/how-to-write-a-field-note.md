---
title: How to Write a Field Note
sidebar_position: 2
description: "The template and acceptance criteria of a field note, a short account of applying the model to a real chain, and how notes change the model."
keywords: ["integration architecture", "lessons learned", "field notes"]
image: /img/previews/field-notes.png
---

What happened when the model met a real integration chain? A field note answers that in a page, which says what was tried, what came of it, and what RMIA should learn. Notes are how the model stays honest. Its principles change on cases, never on opinions, and this is where the cases get written down.

![From the field to the model](/img/diagrams/42-field-note-loop.drawio.png)

## What a field note is for

![Yam rests beside a campfire, next to an open notebook](/img/illustrations/field-notes-campfire.svg)

| A field note can | Example |
|---|---|
| Show a principle that held under pressure | A team kept retries in the connector during a peak, and the ERP survived a slowdown that used to take it down |
| Show a principle that cost more than it protected | The double translation of [A1](/principles/a-separation-of-responsibilities) for a single consumer of a stable system, measured in delivery time |
| Show a principle regularly bypassed | Five derogations to [C2](/principles/c-circulation) in a year, all for the same kind of read |
| Answer, or sharpen, an open question | A case where the boundary of [Q3](/model/limits-and-open-questions) fell clearly on one side |
| Reveal a gap | A situation the model does not cover at all |

Case studies and field notes do different jobs. A case study walks through a whole chain as the model would design it, from the situation to the governance. A note is narrower (one situation, one lesson) and it is allowed to be uncomfortable, for instance when a principle followed to the letter made things worse.

![Five things a field note can show](/img/diagrams/340-note-purposes.drawio.png)

## The template

Five sections, always in the same order, each kept short. A good note fits on one screen.

| Section | What it says |
|---|---|
| Context | The organization in general terms (sector, size, number of systems and teams), the chain concerned, and what was at stake |
| What was tried | The design, the principles it applied, and any derogation |
| What happened | Facts, with figures where they exist, such as delays, volumes, incidents, delivery time |
| Principles involved | The identifiers (A3, C2, E5) and, for each, whether the case supports it, strains it or contradicts it |
| What the model should learn | A proposal, which can be nothing, a clarification, a new hard case, a new pattern, or a change of level |

In the front matter go a title that states the lesson, a one-sentence `description`, and the identifiers concerned in `principles`, as in this header:

```markdown
---
title: Retries in Two Places Took Down the ERP During a Sales Peak
description: Retries configured both in the mesh and in the connector multiplied calls to the ERP during a peak; moving them to the connector alone fixed it.
principles: [E4, C1]
---
```

![A field note is a front matter and five short sections](/img/diagrams/341-note-template.drawio.png)

## An example of the form

Below is an illustrative note, written to show the shape and the level of detail expected; it describes no real organization. Notice how much of it is numbers (forty stores, three retries times two, nine calls, forty minutes, four minutes). That is what lets a maintainer weigh the lesson.

> **Context.** A retailer with forty stores and a web shop; one ERP, one WMS, six integration teams. The web order chain follows the model, with retries configured both in the service mesh and in the ERP connector.
>
> **What was tried.** The connector retried technical errors three times; the mesh retried failed calls twice. Each setting had been added by a different team after a different incident.
>
> **What happened.** During the first day of the sales, the ERP slowed down. Each slow call produced up to nine calls. The ERP stopped answering for forty minutes. After the retries were removed from the mesh, the same load at the next peak caused a slowdown of four minutes and no outage.
>
> **Principles involved.** [E4](/principles/e-reliability) is supported, with retries at one level only. [C1](/principles/c-circulation) is supported, since the single direction made it easy to see where retries could be.
>
> **What the model should learn.** Add to E4 a verification: the effective number of attempts on each path is computed from all configured retries, and must equal the number the connector owner expects.

![The example in one picture, retries at two levels and then at one](/img/diagrams/342-note-example.drawio.png)

## What makes a note acceptable

| Criterion | What the reviewer checks |
|---|---|
| Facts | "Delivery took three weeks instead of one" is evidence; "it felt heavy" is not |
| Identifiers | The note names the principles it involves; without them it cannot change the model |
| Consent | No customer, partner or person is named without their written agreement; sector and size are enough |
| Honesty | A principle that failed is reported as plainly as one that held; those notes teach the most |
| Scope | One lesson per note; two lessons make two notes |

## How a note changes the model

Once merged, a note is linked from the page of every principle it involves. One note rarely changes anything by itself. When several point the same way, though, the maintainers open a change to the model, which may take the form of a new hard case on a principle page, a new pattern, a new case study, or a change of level from should to must or back. That change follows the usual process ([proposing a change](/contributing/proposing-a-change)), with the notes as its evidence.

![Several notes that point the same way open a change to the model](/img/diagrams/344-note-to-change.drawio.png)

## How to submit a note

1. Create a file in `docs/field-notes/`, named after the lesson in lowercase words separated by hyphens.
2. Fill in the five sections and the front matter.
3. Open a pull request. A maintainer checks the form, the absence of names and the identifiers, then merges it.

![The path of a field note from a file to the principle pages](/img/diagrams/343-note-acceptance.drawio.png)

## See also

- [Proposing a change to the model](/contributing/proposing-a-change)
- [Limits, trade-offs and open questions](/model/limits-and-open-questions)
- [Writing and diagram style](/contributing/writing-and-diagram-style)
