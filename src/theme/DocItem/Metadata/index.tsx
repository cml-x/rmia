import React from 'react';
import Metadata from '@theme-original/DocItem/Metadata';
import type MetadataType from '@theme/DocItem/Metadata';
import type {WrapperProps} from '@docusaurus/types';
import Head from '@docusaurus/Head';
import {useDoc} from '@docusaurus/plugin-content-docs/client';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {pageTitle} from '../../page-title';

type Props = WrapperProps<typeof MetadataType>;

// Describes each page to search engines and agents as a technical article of the RMIA model.
export default function MetadataWrapper(props: Props): JSX.Element {
  const {metadata, frontMatter} = useDoc();
  const {siteConfig} = useDocusaurusContext();
  const site = siteConfig.url.replace(/\/$/, '');
  const image = (frontMatter as {image?: string}).image;
  const publisher = {'@type': 'Organization', name: 'Camel eXchange LLC', url: 'https://www.rmia.io'};
  const article = {
    '@context': 'https://schema.org',
    '@type': 'TechArticle',
    headline: metadata.title,
    description: metadata.description,
    url: site + metadata.permalink.replace(/\/?$/, '/'),
    inLanguage: 'en',
    keywords: frontMatter.keywords,
    ...(image ? {image: site + image} : {}),
    ...(metadata.lastUpdatedAt ? {dateModified: new Date(metadata.lastUpdatedAt).toISOString()} : {}),
    license: 'https://creativecommons.org/licenses/by/4.0/',
    isAccessibleForFree: true,
    author: publisher,
    publisher,
    isPartOf: {'@type': 'WebSite', name: 'RMIA', url: site + '/'},
  };
  return (
    <>
      <Metadata {...props} />
      <Head>
        <title>{pageTitle(metadata.title)}</title>
        <meta property="og:title" content={pageTitle(metadata.title)} />
        <meta name="twitter:card" content="summary_large_image" />
        <link rel="alternate" type="text/markdown" href={`${site}${metadata.permalink.replace(/\/$/, '') || '/index'}.md`} />
        <script type="application/ld+json">{JSON.stringify(article)}</script>
      </Head>
    </>
  );
}
