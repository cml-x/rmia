import React from 'react';
import Page from '@theme-original/DocCategoryGeneratedIndexPage';
import type PageType from '@theme/DocCategoryGeneratedIndexPage';
import type {WrapperProps} from '@docusaurus/types';
import Head from '@docusaurus/Head';
import {pageTitle} from '../page-title';

type Props = WrapperProps<typeof PageType>;

export default function GeneratedIndexWrapper(props: Props): JSX.Element {
  const title = pageTitle(props.categoryGeneratedIndex.title);
  return (
    <>
      <Page {...props} />
      <Head>
        <title>{title}</title>
        <meta property="og:title" content={title} />
      </Head>
    </>
  );
}
