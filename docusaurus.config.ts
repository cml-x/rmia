import {themes as prismThemes} from 'prism-react-renderer';
import type {Config} from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';
import {MODEL_VERSION} from './src/version';

const REPOSITORY = 'https://github.com/cml-x/rmia';

const siteUrl = (value: string | undefined, fallback: string) => (value ?? fallback).replace(/\/$/, '');

const sites = {
  www: siteUrl(process.env.PUBLIC_WWW_URL, 'https://www.rmia.io'),
  blog: siteUrl(process.env.PUBLIC_BLOG_URL, 'https://blog.rmia.io'),
  docs: siteUrl(process.env.PUBLIC_DOCS_URL, 'https://docs.rmia.io'),
  legal: siteUrl(process.env.PUBLIC_LEGAL_URL, 'https://legal.rmia.io'),
  app: siteUrl(process.env.PUBLIC_APP_URL, 'https://platform.rmia.io'),
};

const codeTheme = {
  ...prismThemes.vsDark,
  plain: {color: '#f4f4f4', backgroundColor: '#161616'},
};

const config: Config = {
  title: 'RMIA',
  tagline: 'The open reference model for integration architecture, with its roles, principles, patterns, case studies and a reference implementation',
  favicon: 'favicon.svg',

  future: {
    v4: true,
  },

  url: 'https://model.rmia.io',
  baseUrl: '/',
  trailingSlash: true,

  organizationName: 'cml-x',
  projectName: 'rmia',

  onBrokenLinks: 'throw',

  customFields: {
    sites,
  },

  headTags: [
    {tagName: 'link', attributes: {rel: 'alternate', type: 'text/plain', title: 'Index for AI agents', href: '/llms.txt'}},
    {tagName: 'script', attributes: {type: 'application/ld+json'}, innerHTML: JSON.stringify({
      '@context': 'https://schema.org',
      '@graph': [
        {'@type': 'WebSite', '@id': 'https://model.rmia.io/#site', name: 'RMIA', url: 'https://model.rmia.io/',
          description: 'The open reference model for integration architecture, with its roles, principles, patterns, case studies and a reference implementation.',
          inLanguage: 'en', license: 'https://creativecommons.org/licenses/by/4.0/',
          publisher: {'@id': 'https://www.rmia.io/#organization'}},
        {'@type': 'Organization', '@id': 'https://www.rmia.io/#organization', name: 'Camel eXchange LLC', url: 'https://www.rmia.io',
          logo: 'https://model.rmia.io/icon-192.png'},
      ],
    })},
    {tagName: 'link', attributes: {rel: 'icon', href: '/favicon.ico', sizes: '48x48'}},
    {tagName: 'link', attributes: {rel: 'icon', type: 'image/png', sizes: '192x192', href: '/icon-192.png'}},
    {tagName: 'link', attributes: {rel: 'apple-touch-icon', href: '/apple-touch-icon.png'}},
  ],

  i18n: {
    defaultLocale: 'en',
    locales: ['en'],
  },

  presets: [
    [
      'classic',
      {
        docs: {
          sidebarPath: './sidebars.ts',
          routeBasePath: '/',
          editUrl: `${REPOSITORY}/edit/main/`,
          showLastUpdateTime: true,
          versions: {current: {label: MODEL_VERSION}},
        },
        blog: false,
        sitemap: {
          lastmod: 'date',
          changefreq: null,
          priority: null,
          ignorePatterns: ['/search/**'],
        },
        theme: {
          customCss: './src/css/custom.css',
        },
      } satisfies Preset.Options,
    ],
  ],

  plugins: ['./src/plugins/llms-txt.ts'],

  themes: [
    [
      '@easyops-cn/docusaurus-search-local',
      {
        hashed: true,
        language: ['en'],
        indexDocs: true,
        indexBlog: false,
        indexPages: false,
        docsRouteBasePath: '/',
        highlightSearchTermsOnTargetPage: true,
      },
    ],
  ],

  themeConfig: {
    image: 'img/previews/home.png',
    metadata: [
      {name: 'keywords', content: 'integration architecture, reference model, enterprise integration patterns, integration principles, event-driven architecture, Apache Camel, Apache Kafka'},
      {name: 'twitter:card', content: 'summary_large_image'},
    ],
    colorMode: {
      respectPrefersColorScheme: true,
    },
    navbar: {
      title: '',
      logo: {
        alt: 'RMIA',
        src: 'img/logo.svg',
        srcDark: 'img/logo-dark.svg',
        width: 90,
        height: 32,
      },
      items: [
        {to: '/model/', label: 'Model', position: 'left'},
        {to: '/principles/', label: 'Principles', position: 'left'},
        {to: '/patterns/', label: 'Patterns', position: 'left'},
        {to: '/naming/', label: 'Naming', position: 'left'},
        {to: '/case-studies/', label: 'Case studies', position: 'left'},
        {to: '/ai-and-agents/', label: 'AI and agents', position: 'left'},
        {to: '/field-notes/', label: 'Field notes', position: 'left'},
        {href: REPOSITORY, label: 'GitHub', position: 'right'},
      ],
    },
    prism: {
      theme: codeTheme,
      darkTheme: codeTheme,
      additionalLanguages: ['bash', 'yaml', 'java'],
    },
  } satisfies Preset.ThemeConfig,
};

export default config;
