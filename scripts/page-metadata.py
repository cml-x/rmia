"""Writes the description, keywords, preview image and search title of every page into its front matter.
Usage: python scripts/page-metadata.py  (from the root of the site; run again after editing PAGES)."""
import json
import re
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"

KEYWORDS = {
    "": ["integration architecture", "reference model", "enterprise integration", "integration principles", "integration patterns"],
    "model": ["integration architecture", "layered integration model", "entries", "business flows", "connectors", "event bus"],
    "principles": ["integration principles", "integration architecture", "integration governance", "event-driven architecture"],
    "patterns": ["integration patterns", "enterprise integration patterns", "event-driven architecture", "Apache Camel"],
    "case-studies": ["integration case study", "ERP integration", "EDI integration", "integration architecture"],
    "reference-implementation": ["Apache Camel", "Apache Kafka", "Kubernetes", "service mesh", "API gateway", "GitOps"],
    "naming": ["naming conventions", "integration naming", "Kafka topic naming", "Apache Camel route naming", "integration catalog", "integration architecture"],
    "ai-and-agents": ["AI agents", "agentic integration", "integration architecture", "tool access for agents", "LLM in integration", "Model Context Protocol"],
    "field-notes": ["integration architecture", "lessons learned", "field notes"],
    "contributing": ["integration architecture", "open reference model", "contributing"],
}

# path: (title or None, sidebar label or None, description)
PAGES = {
    "intro.md": (None, None, "RMIA is an open reference model for integration architecture, with roles, 29 principles, patterns, case studies and a reference implementation, under CC BY 4.0."),
    "model/layered-overview.md": (None, None, "The three roles of the integration model, entries, business flows and connectors, the event bus, and the single direction synchronous calls follow."),
    "model/scope-and-assumptions.md": (None, None, "What the RMIA integration model covers, the organizations it assumes, and the meaning of the normative terms must, should and may."),
    "model/vocabulary.md": (None, None, "Glossary of about sixty terms of the integration model, from entry and published language to idempotency key and derogation, each with what it is confused with."),
    "model/integration-chain-anatomy.md": (None, None, "The steps every integration chain follows from trigger to effect, and the role that owns each of the five kinds of trigger."),
    "model/component-boundaries.md": (None, None, "How entries, business flows and connectors are divided into deployable components, and what the boundary of each role protects."),
    "model/lifecycle-of-components-and-contracts.md": (None, None, "How integration components and their contracts are created, versioned, tested against their consumers and retired without breaking anyone."),
    "model/blind-spots-of-naive-layering.md": (None, None, "What a plain three-layer integration model misses (schedules, files, data changes, waits, event loops) and the principles that cover each gap."),
    "model/limits-and-open-questions.md": (None, None, "The thirteen open questions of the model, from the cost of double translation to AI agents across domains, with the current position on each."),
    "model/conformance-checklist.md": (None, None, "Seventeen checks to review an integration chain before production, each with its principles, how to answer it and the evidence expected."),
    "principles/a-separation-of-responsibilities.md": ("Separation of Responsibilities in Integration (Principles A1 to A4)", "A · Separation of Responsibilities",
        "Principles A1 to A4 separate translation from decision, give each format one translator and each system object one access point, and name an owner for everything."),
    "principles/b-contracts-and-data.md": ("Contracts and Data in Integration (Principles B1 to B4)", "B · Contracts and Data",
        "Principles B1 to B4 make components depend on contracts, give each domain a published language, keep contracts compatible and data with one source of truth."),
    "principles/c-circulation.md": ("Circulation of Data Between Components (Principles C1 to C5)", "C · Circulation",
        "Principles C1 to C5 set the direction of synchronous calls, make events the default, require complete facts, move large files by reference and forbid event loops."),
    "principles/d-triggering.md": ("Triggering of Integration Chains (Principles D1 to D4)", "D · Triggering",
        "Principles D1 to D4 give each trigger to the role that owns the decision, declare it, alert when it does not come and guarantee one execution per trigger."),
    "principles/e-reliability.md": ("Reliability of Integration Chains (Principles E1 to E6)", "E · Reliability",
        "Principles E1 to E6 make processing replayable, tolerate partial failure, lose nothing silently, place error handling and waits, and check consistency."),
    "principles/f-governance.md": ("Governance of an Integration Estate (Principles F1 to F6)", "F · Governance",
        "Principles F1 to F6 keep an integration estate declared, checked by machines, traceable end to end, compared with reality, product-neutral and explicit about derogations."),
    "patterns/request-through-an-entry.md": (None, None, "A synchronous answer through an entry, a business flow and a connector, with decreasing timeouts, one level of retries and idempotent writes."),
    "patterns/reference-data-by-events.md": (None, None, "Distribute items, prices and customers as complete events, so each consumer keeps a local copy instead of reading the master system at every use."),
    "patterns/file-ingestion-by-reference.md": (None, None, "Ingest partner files safely by detecting complete files, rejecting duplicates by fingerprint, storing the file and publishing only its reference."),
    "patterns/command-event-pair.md": (None, None, "Run long operations such as extractions with a command and a completion event, instead of a synchronous call that times out and is retried."),
    "patterns/scheduled-run-with-single-execution.md": (None, None, "Run a business schedule once whatever the number of instances, with a declared window, an absence alert and idempotent steps."),
    "patterns/change-capture-at-the-connector.md": (None, None, "Turn changes inside a system into events at its connector, by log-based capture or polling with a resume point, without republishing its own writes."),
    "patterns/wait-with-a-deadline.md": (None, None, "Persist every wait of a business process with an owner, a deadline and a planned action, so acknowledgments and dates are never forgotten."),
    "patterns/compensation-across-steps.md": (None, None, "Undo the completed steps of a multi-system process when a later step fails, with compensating actions owned by the business flow (saga)."),
    "patterns/partner-in-and-out.md": (None, None, "Integrate a partner that both sends and receives with an entry for what comes in and a connector for what goes out, each with its own contract."),
    "patterns/single-access-to-a-core-system.md": (None, None, "Make a core system such as the ERP reachable through its connector only, with independent locks and an automatic proof that no other path exists."),
    "case-studies/monthly-billing-close.md": (None, None, "A monthly invoicing run against the ERP, with a business schedule, a command and event pair, a file by reference, idempotent invoices and partial failure."),
    "case-studies/edi-orders-from-a-distributor.md": (None, None, "EDI order files from a distributor read once, orders created in the ERP, an order response returned and its acknowledgment awaited with a deadline."),
    "case-studies/erp-prices-with-an-effective-date.md": (None, None, "Prices entered in the ERP for a future date, captured as events, activated at midnight by the pricing flow and reconciled every night across channels."),
    "case-studies/web-order-capture.md": (None, None, "A web order confirmed synchronously against stock and the ERP, with the warehouse moved behind an event so its outages never stop sales."),
    "case-studies/shared-item-master.md": (None, None, "Moving the web shop, warehouse and reporting from direct ERP reads to one stream of complete item events, with a local copy per consumer."),
    "case-studies/onboarding-a-carrier.md": (None, None, "Adding a carrier's hourly tracking files with no new connector, through a new source in an existing entry, a reviewed schema and a declared outgoing path."),
    "case-studies/refused-direct-access.md": (None, None, "A team asks for direct access to the ERP database; the locks refuse it, and an existing event stream serves the need within the rules."),
    "case-studies/erp-replacement.md": (None, None, "Why replacing the ERP in an estate built on the model touches only its connectors, and why meaning, migration and old accesses stay hard."),
    "reference-implementation/principle-to-mechanism-mapping.md": (None, None, "Each of the 29 RMIA principles mapped to the mechanism that realizes it with Apache Camel, Kafka, Kubernetes, a service mesh and an API gateway."),
    "reference-implementation/trigger-typology.md": (None, None, "Requests, files, schedules, events and data changes implemented with Apache Camel and Kubernetes, run once, and watched for absence."),
    "reference-implementation/api-gateway.md": (None, None, "The API gateway as the only door for north-south traffic, with authentication, quotas and versions, exposing entries and never connectors."),
    "reference-implementation/service-mesh.md": (None, None, "East-west traffic governed with Istio through mutual TLS, deny by default, authorization per operation and controlled egress, with YAML examples."),
    "reference-implementation/event-bus.md": (None, None, "Apache Kafka as the event bus, with topic naming, one producer per topic, a schema registry, access rights and error queues, and Strimzi examples."),
    "reference-implementation/camel-connectors.md": (None, None, "System connectors with Apache Camel, covering business operations, change capture, translation, protection of the system and what a connector never does."),
    "reference-implementation/camel-business-flows.md": (None, None, "Business flows with Apache Camel, from orchestration inside a domain and choreography between domains to compensation, naming and deployment."),
    "reference-implementation/camel-entries.md": (None, None, "Entries with Apache Camel, with validation at the border, normalization to the published language, a correlation identifier and one channel per emitter."),
    "reference-implementation/common-foundation.md": (None, None, "The Camel starter, Kamelets and published-language schemas every integration inherits, with the repository layout and naming conventions."),
    "reference-implementation/kubernetes-gitops-and-policies.md": (None, None, "Kubernetes, GitOps with Argo CD, policies as code with Kyverno or OPA, and the five locks that keep the ERP reachable by its connector only."),
    "reference-implementation/governance-roles-and-catalog.md": (None, None, "Roles and RACI, lifecycle of a flow, catalog, criticality classes, observability and the access request circuit of an integration estate."),
    "reference-implementation/from-api-led-connectivity.md": (None, None, "Experience, process and system APIs mapped to the entries, business flows and connectors of RMIA, with the points where the correspondence stops."),
    "naming/naming-rules.md": (None, "Naming rules", "Seven rules for naming entries, flows, connectors, topics and routes so that a name states the role, the scope and the owner of a component."),
    "naming/entries-flows-and-connectors.md": (None, "Entries, flows, connectors", "How to name entries by channel, business flows by domain and process, connectors by system instance and object set, and their routes and operations."),
    "naming/ecosystems/kafka-topics-and-consumer-groups.md": (None, "Kafka topics", "Kafka topic names for events, commands, versions and error queues, with consumer groups, Kafka users and schema subjects derived from them."),
    "naming/codification-of-integration-chains.md": (None, "Chain codification", "A stable code for each end-to-end integration chain, owned by its domain, used in the catalog, changes and run books, and mapped to legacy interface codes."),
    "naming/projects-repositories-and-environments.md": (None, "Projects and environments", "Repositories laid out by role, namespaces by domain and layer, labels on every resource, and environments carried by the platform, never by component names."),
    "naming/adapting-naming-to-an-organization.md": (None, "Adapting the conventions", "What the model fixes in names and what each organization sets for entities and countries, several instances of a system, mergers, partners and legacy names."),
    "naming/ecosystems/databases-and-change-data-capture.md": (None, "Databases and CDC", "Database users, schemas, CDC topics, replication slots and outbox tables named after the connector that owns them, with the rule for engines that refuse hyphens."),
    "naming/ecosystems/edi-and-b2b-exchanges.md": (None, "EDI and B2B", "Partner codes, partner profiles, EDIFACT and X12 message types, AS2 identifiers, folders and file names of B2B exchanges, mapped to the names of the model."),
    "naming/ecosystems/files-and-batch-transfers.md": (None, "Files and batches", "Buckets, object keys, file names, schedules, run identifiers, manifests and archives named so that a file or a run can be traced to its chain and owner."),
    "naming/ecosystems/message-queues.md": (None, "Message queues", "Names for queues, reply and backout queues, queue managers, vhosts, exchanges and routing keys when a system still speaks JMS, IBM MQ or AMQP."),
    "naming/ecosystems/rest-and-http-apis.md": (None, "REST and HTTP APIs", "API products, base paths, resources, operation ids, headers and API consumers named from the published language, while components keep the names of their roles."),
    "naming/ecosystems/saas-applications.md": (None, "SaaS applications", "Names for SaaS systems behind connectors, with system codes by role, one connector per tenant, integration users, inbound notifications and external IDs."),
    "naming/ecosystems/sap-integration.md": (None, "SAP", "How IDocs, BAPIs, RFC destinations, OData services and SAP organizational units stay inside connectors, while names outside speak the published language."),
    "ai-and-agents/where-ai-agents-fit.md": (None, None, "An AI agent takes one of three places in the integration model, as an emitter behind an entry, as inference inside a component, or as a business flow."),
    "ai-and-agents/principles-applied-to-ai-agents.md": (None, None, "The 29 integration principles read for AI agents and model inference, showing which hold as written and which need a reading, with seven extra checks."),
    "ai-and-agents/agent-tool-access-through-an-entry.md": (None, None, "Give an AI agent tools without giving it systems, as operations of published contracts behind an entry, with idempotency, quotas and approvals."),
    "ai-and-agents/model-inference-inside-a-component.md": (None, None, "Rules for calling a language model inside an entry, a business flow or a connector, with validated output, recorded decisions, replay and versions."),
    "field-notes/how-to-write-a-field-note.md": (None, None, "The template and acceptance criteria of a field note, a short account of applying the model to a real chain, and how notes change the model."),
    "contributing/proposing-a-change.md": (None, None, "How to propose a change to a principle, pattern, case study or field note, the evidence a change needs, and how the maintainers decide."),
    "contributing/writing-and-diagram-style.md": (None, None, "Normative terms, page templates, naming, page metadata and diagram style that every RMIA page follows, so the model reads as one text."),
}


def yaml_str(value):
    return json.dumps(value, ensure_ascii=False)


for rel, (title, label, description) in PAGES.items():
    path = DOCS / rel
    text = path.read_text(encoding="utf-8")
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    fields = [line for line in match.group(1).split("\n")
              if not re.match(r"(description|keywords|image|sidebar_label):", line)
              and not (title and line.startswith("title:"))]
    section = rel.split("/")[0] if "/" in rel else ""
    preview = f"/img/previews/{section or 'home'}.png"
    head = []
    if title:
        head.append(f"title: {yaml_str(title)}")
    head += [line for line in fields if line.startswith("title:")]
    if label:
        head.append(f"sidebar_label: {yaml_str(label)}")
    rest = [line for line in fields if not line.startswith("title:")]
    meta = [f"description: {yaml_str(description)}", f"keywords: {yaml_str(KEYWORDS[section])}", f"image: {preview}"]
    front = "\n".join(head + rest + meta)
    path.write_text(f"---\n{front}\n---\n" + text[match.end():], encoding="utf-8", newline="\n")
    if len(description) > 170:
        print(f"long description ({len(description)}): {rel}")

missing = sorted(str(p.relative_to(DOCS)).replace("\\", "/") for p in DOCS.rglob("*.md"))
missing = [m for m in missing if m not in PAGES]
if missing:
    print("pages without metadata:", missing)
