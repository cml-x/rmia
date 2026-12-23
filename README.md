# RMIA

RMIA (Reference Model for Integration Architecture) is an open model, published at `model.rmia.io`. It describes three roles (entry, business flow, connector) and an event bus, twenty-nine principles in six families, generic integration patterns, case studies and field notes. The model names no product; a separate section shows one way to realize it.

## Layout of the repository

| Path | Content |
|---|---|
| `docs/model/` | The normative model: scope, vocabulary, layers, component boundaries, lifecycle, limits, conformance checklist |
| `docs/principles/` | One page per family, A to F; each principle keeps its identifier (A1, C2) |
| `docs/patterns/` | Generic integration patterns, each tied to the principles it applies |
| `docs/case-studies/` | The model applied to real situations |
| `docs/reference-implementation/` | Apache Camel, Apache Kafka, Kubernetes, a service mesh and an API gateway, as one example |
| `docs/ai-and-agents/` | The model applied to AI agents and model inference |
| `docs/field-notes/` | Lessons from applying the model |
| `docs/contributing/` | How to propose a change, writing and diagram style |
| `diagrams/` | Sources of the diagrams: `build-diagrams.py` writes the `.drawio` files |
| `static/img/diagrams/` | Diagrams exported as `.drawio.png`, which draw.io can open and edit |
| `static/img/illustrations/` | Line drawings with Yam, the RMIA Platform mascot |

A page that is planned and not written yet carries an "Outline" note with what it covers and its source.

## Version

The number and the date of the current version are in `src/version.ts`, which feeds the foot of every page and `llms.txt`. [CHANGELOG.md](CHANGELOG.md) says what each version contains.

## Run the site

```bash
npm install
npm run start    # local preview
npm run build    # static site in build/
```

The site is built with Docusaurus. Every page has an "Edit this page" link to this repository. The build reads the date of the last change of each page from Git, so it runs only inside a clone.

## Search engines and AI agents

| What | Where it comes from |
|---|---|
| Title, description, keywords and preview image of each page | Front matter, written by `python scripts/page-metadata.py` from its `PAGES` table: edit the table, then run the script |
| Preview images (1200 x 630), one per section | `python scripts/previews.py`, drawn with Edge headless into `static/img/previews/` |
| `sitemap.xml` | Docusaurus, with the date of the last change of each page |
| `llms.txt`, `llms-full.txt` and one `.md` file per page | `src/plugins/llms-txt.ts`, at build time |
| Structured data (`TechArticle`, `BreadcrumbList`, `WebSite`) | `src/theme/DocItem/Metadata/` and `headTags` in `docusaurus.config.ts` |

A new page gets its line in `PAGES` before it is published: a description of at most about 160 characters that says what the page gives the reader.

## Diagrams

Diagrams use the palette of the site: ink `#161616`, blue `#0f62fe`, gray for what is external, red `#da1e28` for what a rule forbids, right angles, IBM Plex Sans.

```bash
python diagrams/build-diagrams.py
for f in diagrams/*.drawio; do drawio -x -f png -e -b 10 -s 2 -o "static/img/diagrams/$(basename "$f").png" "$f"; done
```

The site holds 363 diagrams. Numbers group them by section: 01 to 09 the model overview, 10 to 19 the patterns, 20 to 27 the case studies, 30 to 42 the reference implementation and the contributing pages, 50 to 52 the AI section, then one range per section for the diagrams placed under each heading: 100 to 149 principles, 150 to 219 model, 220 to 289 patterns, 290 to 359 case studies, field notes and contributing, 360 to 449 reference implementation and AI. The sources are grouped the same way in `diagrams/sets/`; `diagrams/drawing.py` holds the shared style.

| Page | Diagrams |
|---|---|
| `docs/ai-and-agents/agent-tool-access-through-an-entry.md` | 9: 51, 433, 434, 435, 436, 437, 438, 439, 440 |
| `docs/ai-and-agents/model-inference-inside-a-component.md` | 9: 52, 441, 442, 443, 444, 445, 446, 447, 448 |
| `docs/ai-and-agents/principles-applied-to-ai-agents.md` | 3: 430, 431, 432 |
| `docs/ai-and-agents/where-ai-agents-fit.md` | 8: 50, 423, 424, 425, 426, 427, 428, 429 |
| `docs/case-studies/edi-orders-from-a-distributor.md` | 7: 21, 296, 297, 298, 299, 300, 301 |
| `docs/case-studies/erp-prices-with-an-effective-date.md` | 7: 22, 302, 303, 304, 305, 306, 307 |
| `docs/case-studies/erp-replacement.md` | 7: 27, 334, 335, 336, 337, 338, 339 |
| `docs/case-studies/monthly-billing-close.md` | 7: 20, 290, 291, 292, 293, 294, 295 |
| `docs/case-studies/onboarding-a-carrier.md` | 8: 25, 321, 322, 323, 324, 325, 326, 327 |
| `docs/case-studies/refused-direct-access.md` | 7: 26, 328, 329, 330, 331, 332, 333 |
| `docs/case-studies/shared-item-master.md` | 8: 24, 314, 315, 316, 317, 318, 319, 320 |
| `docs/case-studies/web-order-capture.md` | 7: 23, 308, 309, 310, 311, 312, 313 |
| `docs/contributing/proposing-a-change.md` | 5: 41, 345, 346, 347, 348 |
| `docs/contributing/writing-and-diagram-style.md` | 5: 349, 350, 351, 352, 353 |
| `docs/field-notes/how-to-write-a-field-note.md` | 6: 42, 340, 341, 342, 343, 344 |
| `docs/intro.md` | 3: 150, 151, 152 |
| `docs/model/blind-spots-of-naive-layering.md` | 11: 173, 194, 195, 196, 197, 198, 199, 200, 201, 202, 203 |
| `docs/model/component-boundaries.md` | 7: 7, 180, 181, 182, 183, 184, 185 |
| `docs/model/conformance-checklist.md` | 4: 9, 157, 218, 219 |
| `docs/model/integration-chain-anatomy.md` | 7: 3, 168, 169, 170, 171, 172, 173 |
| `docs/model/layered-overview.md` | 9: 1, 2, 8, 174, 175, 176, 177, 178, 179 |
| `docs/model/lifecycle-of-components-and-contracts.md` | 9: 5, 186, 187, 188, 189, 190, 191, 192, 193 |
| `docs/model/limits-and-open-questions.md` | 15: 42, 204, 205, 206, 207, 208, 209, 210, 211, 212, 213, 214, 215, 216, 217 |
| `docs/model/scope-and-assumptions.md` | 8: 152, 153, 154, 155, 156, 157, 158, 159 |
| `docs/model/vocabulary.md` | 9: 152, 160, 161, 162, 163, 164, 165, 166, 167 |
| `docs/patterns/change-capture-at-the-connector.md` | 7: 15, 255, 256, 257, 258, 259, 260 |
| `docs/patterns/command-event-pair.md` | 7: 13, 241, 242, 243, 244, 245, 246 |
| `docs/patterns/compensation-across-steps.md` | 7: 17, 269, 270, 271, 272, 273, 274 |
| `docs/patterns/file-ingestion-by-reference.md` | 7: 12, 234, 235, 236, 237, 238, 239 |
| `docs/patterns/partner-in-and-out.md` | 7: 18, 276, 277, 278, 279, 280, 281 |
| `docs/patterns/reference-data-by-events.md` | 7: 11, 227, 228, 229, 230, 231, 232 |
| `docs/patterns/request-through-an-entry.md` | 7: 10, 220, 221, 222, 223, 224, 225 |
| `docs/patterns/scheduled-run-with-single-execution.md` | 7: 14, 248, 249, 250, 251, 252, 253 |
| `docs/patterns/single-access-to-a-core-system.md` | 7: 19, 283, 284, 285, 286, 287, 288 |
| `docs/patterns/wait-with-a-deadline.md` | 7: 16, 262, 263, 264, 265, 266, 267 |
| `docs/principles/a-separation-of-responsibilities.md` | 6: 100, 101, 102, 103, 104, 105 |
| `docs/principles/b-contracts-and-data.md` | 6: 108, 109, 110, 111, 112, 113 |
| `docs/principles/c-circulation.md` | 8: 2, 115, 116, 117, 118, 119, 120, 121 |
| `docs/principles/d-triggering.md` | 6: 123, 124, 125, 126, 127, 128 |
| `docs/principles/e-reliability.md` | 8: 129, 130, 131, 132, 133, 134, 135, 136 |
| `docs/principles/f-governance.md` | 7: 138, 139, 140, 141, 142, 143, 144 |
| `docs/reference-implementation/api-gateway.md` | 6: 32, 373, 374, 375, 376, 377 |
| `docs/reference-implementation/camel-business-flows.md` | 5: 36, 395, 396, 397, 398 |
| `docs/reference-implementation/camel-connectors.md` | 5: 35, 391, 392, 393, 394 |
| `docs/reference-implementation/camel-entries.md` | 6: 37, 400, 401, 402, 403, 404 |
| `docs/reference-implementation/common-foundation.md` | 6: 38, 405, 406, 407, 408, 409 |
| `docs/reference-implementation/event-bus.md` | 8: 34, 384, 385, 386, 387, 388, 389, 390 |
| `docs/reference-implementation/governance-roles-and-catalog.md` | 9: 40, 415, 416, 417, 418, 419, 420, 421, 422 |
| `docs/reference-implementation/kubernetes-gitops-and-policies.md` | 6: 39, 410, 411, 412, 413, 414 |
| `docs/reference-implementation/principle-to-mechanism-mapping.md` | 7: 30, 360, 361, 362, 363, 364, 365 |
| `docs/reference-implementation/service-mesh.md` | 7: 33, 378, 379, 380, 381, 382, 383 |
| `docs/reference-implementation/trigger-typology.md` | 8: 31, 366, 367, 368, 369, 370, 371, 372 |

## Drawings of the section galleries

Each card of a section gallery shows a small drawing of its page, defined in `src/theme/DocCard/Layout/drawings.tsx` and keyed by the last segment of the page path. A new page gets its own entry there; without one, its card shows the drawing of its section.

## Illustrations

Illustrations are line drawings: strokes of 2, right angles, ink and one blue, no text inside the drawing. Yam carries the blue square, which stands for the message.

| Illustration | Page |
|---|---|
| `agent-at-the-gate` | `docs/ai-and-agents/where-ai-agents-fit.md` |
| `caravan-of-events` | `docs/principles/c-circulation.md` |
| `crossing-the-roles` | `docs/intro.md` |
| `field-notes-campfire` | `docs/field-notes/how-to-write-a-field-note.md` |
| `many-links-to-one-route` | `docs/model/scope-and-assumptions.md` |
| `one-door-per-system` | `docs/principles/a-separation-of-responsibilities.md` |
| `replay-the-journey` | `docs/principles/e-reliability.md` |
| `the-declared-map` | `docs/principles/f-governance.md` |
| `the-trigger-bell` | `docs/principles/d-triggering.md` |
| `two-translations` | `docs/principles/a-separation-of-responsibilities.md` |
| `waiting-at-the-oasis` | `docs/principles/e-reliability.md` |

The Yam scenes are written by `python scripts/illustrations.py static/img/illustrations`, which reuses the exact paths of the mascot from `graphic/mascot/svg`. Each scene keeps a white background, so it shows as a white panel in the dark theme.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Text, diagrams and illustrations are published under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Yam and the RMIA Platform name and logo are trademarks of Camel eXchange LLC and are not covered by that license.
