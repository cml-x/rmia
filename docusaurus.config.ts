import {themes as prismThemes} from 'prism-react-renderer';
import type {Config} from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';

const REPOSITORY = 'https://github.com/cml-x/rmia';

const siteUrl = (value: string | undefined, fallback: string) => (value ?? fallback).replace(/\/$/, '');

const sites = {
  www: siteUrl(process.env.PUBLIC_WWW_URL, 'https://camelx.io'),
  blog: siteUrl(process.env.PUBLIC_BLOG_URL, 'https://blog.camelx.io'),
  docs: siteUrl(process.env.PUBLIC_DOCS_URL, 'https://docs.camelx.io'),
  app: siteUrl(process.env.PUBLIC_APP_URL, 'https://platform.camelx.io'),
};

const codeTheme = {
  ...prismThemes.vsDark,
  plain: {color: '#f4f4f4', backgroundColor: '#161616'},
};

const config: Config = {
  title: 'RMIA',
  tagline: 'The open reference model for integration architecture: roles, principles, patterns, case studies and a reference implementation',
  favicon: 'favicon.svg',

  future: {
    v4: true,
  },

  url: 'https://rmia.camelx.io',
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
        {'@type': 'WebSite', '@id': 'https://rmia.camelx.io/#site', name: 'RMIA', url: 'https://rmia.camelx.io/',
          description: 'The open reference model for integration architecture: roles, principles, patterns, case studies and a reference implementation.',
          inLanguage: 'en', license: 'https://creativecommons.org/licenses/by/4.0/',
          publisher: {'@id': 'https://camelx.io/#organization'}},
        {'@type': 'Organization', '@id': 'https://camelx.io/#organization', name: 'Camel eXchange', url: 'https://camelx.io',
          logo: 'https://rmia.camelx.io/icon-192.png'},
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
