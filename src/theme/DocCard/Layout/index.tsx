import React from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import type {Props} from '@theme/DocCard/Layout';
import CardDrawing, {drawingFor} from './drawings';
import styles from './styles.module.css';

export default function DocCardLayout({item, className, href, title, description}: Props): React.ReactElement {
  const chosen = item.customProps?.drawing;
  return (
    <Link href={href} className={clsx('card', 'theme-doc-card-container', styles.card, className)}>
      <div className={styles.figure}>
        <CardDrawing name={typeof chosen === 'string' ? chosen : drawingFor(href)} />
      </div>
      <div className={styles.body}>
        <h2 className={styles.title} title={title}>{title}</h2>
        {description && <p className={styles.description} title={description}>{description}</p>}
      </div>
    </Link>
  );
}
