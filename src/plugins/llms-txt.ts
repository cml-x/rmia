import {mkdir, readFile, writeFile} from 'node:fs/promises';
import {dirname, join} from 'node:path';
import type {LoadContext, Plugin} from '@docusaurus/types';
import {MODEL_VERSION, MODEL_VERSION_DATE} from '../version';

// Written at build time for AI agents:
// - /llms.txt, the pages in the order of the sidebar, each with its description;
// - /llms-full.txt, the whole model in one Markdown file;
// - /<page>.md, the Markdown of each page next to its HTML.

interface Doc { id: string; title: string; description?: string; permalink: string; source: string; unlisted?: boolean; draft?: boolean; }
interface Item { type: string; id?: string; label?: string; items?: Item[]; link?: { type: string; id?: string; permalink?: string; title?: string; description?: string }; }
interface Version { docs: Doc[]; sidebars: Record<string, Item[]>; }

const SUMMARY = 'RMIA is an open reference model for integration architecture, published under CC BY 4.0. '
  + 'It defines three roles (entry, business flow, connector) and an event bus, 29 principles in six families (A to F) with stable identifiers, '
  + 'integration patterns, case studies, and a reference implementation with Apache Camel, Apache Kafka, Kubernetes, a service mesh and an API gateway. '
  + `The model itself names no product. This is version ${MODEL_VERSION}, ${MODEL_VERSION_DATE}.`;

const GUIDANCE = [
  'Cite principles by their identifier (A1, C2, E4): identifiers never change and are never reused.',
  'The words must, should and may have the normative meaning given in "Scope, Assumptions and Normative Terms".',
  'Each page is also available as Markdown: replace the trailing slash of its URL with ".md".',
];

export default function llmsTxt(context: LoadContext): Plugin {
  let version: Version | undefined;
  const site = context.siteConfig.url.replace(/\/$/, '');
  const mdUrl = (permalink: string) => `${site}${permalink.replace(/\/$/, '') || '/index'}.md`;

  return {
    name: 'llms-txt',

    async allContentLoaded({allContent}) {
      const docs = allContent['docusaurus-plugin-content-docs']?.default as { loadedVersions?: Version[] } | undefined;
      version = docs?.loadedVersions?.[0];
    },

    async postBuild({outDir}) {
      if (!version) {
        console.warn('[llms-txt] no docs content, nothing written');
        return;
      }
      const byId = new Map(version.docs.filter((doc) => !doc.unlisted && !doc.draft).map((doc) => [doc.id, doc]));
      const ordered: Doc[] = [];
      const line = (title: string, permalink: string, description?: string) =>
        `- [${title}](${site}${permalink.replace(/\/?$/, '/')})${description ? `: ${description.replace(/\s+/g, ' ').trim()}` : ''}`;

      const linesOf = (items: Item[]): string[] => items.flatMap((item) => {
        if ((item.type === 'doc' || item.type === 'ref') && item.id && byId.has(item.id)) {
          const doc = byId.get(item.id)!;
          ordered.push(doc);
          return [line(doc.title, doc.permalink, doc.description)];
        }
        if (item.type === 'category') {
          const link = item.link;
          const own = link?.type === 'generated-index' && link.permalink
            ? [line(link.title ?? item.label ?? '', link.permalink, link.description)]
            : [];
          return [...own, ...linesOf(item.items ?? [])];
        }
        return [];
      });

      const sections: string[] = [];
      const loose: Item[] = [];
      for (const item of Object.values(version.sidebars).flat()) {
        if (item.type === 'category') {
          sections.push(`## ${item.label}`, '', ...linesOf([item]), '');
        } else {
          loose.push(item);
        }
      }
      const top = linesOf(loose);

      const index = [
        `# ${context.siteConfig.title}`,
        '',
        `> ${SUMMARY}`,
        '',
        ...GUIDANCE.map((text) => `- ${text}`),
        `- The whole model in one file: ${site}/llms-full.txt`,
        '',
        ...top,
        '',
        ...sections,
        '## Optional',
        '',
        '- [RMIA Platform](https://www.rmia.io/llms.txt): the platform that implements this model and runs the integrations built on it.',
        '',
      ].join('\n');
      await writeFile(join(outDir, 'llms.txt'), index, 'utf8');

      const absolute = (markdown: string) => markdown.replace(/\]\(\/(?!\/)/g, `](${site}/`);
      const full: string[] = [`# ${context.siteConfig.title}`, '', `> ${SUMMARY}`, '', `Source: ${site}/ · License: CC BY 4.0`, ''];
      for (const doc of ordered) {
        const raw = await readFile(join(context.siteDir, doc.source.replace(/^@site\//, '')), 'utf8');
        const body = absolute(raw.replace(/^---\n[\s\S]*?\n---\n/, '').trim());
        const page = [`# ${doc.title}`, '', `URL: ${site}${doc.permalink.replace(/\/?$/, '/')}`, ...(doc.description ? ['', `> ${doc.description}`] : []), '', body, ''].join('\n');
        const target = join(outDir, mdUrl(doc.permalink).slice(site.length));
        await mkdir(dirname(target), {recursive: true});
        await writeFile(target, page, 'utf8');
        let fenced = false;
        const shifted = page.split('\n').map((text) => {
          if (text.startsWith('```')) fenced = !fenced;
          return !fenced && /^#{1,5} /.test(text) ? `#${text}` : text;
        });
        full.push(...shifted, '---', '');
      }
      await writeFile(join(outDir, 'llms-full.txt'), full.join('\n'), 'utf8');
    },
  };
}
