import React, {type ComponentProps} from 'react';
import MDXComponents from '@theme-original/MDXComponents';

const Img = MDXComponents.img;

// A diagram opens at full size in a new tab, where its smallest labels can be read; a Yam
// illustration (SVG) stays narrower than the diagrams.
function DocImage(props: ComponentProps<'img'>): JSX.Element {
  const src = String(props.src ?? '');
  if (src.includes('.drawio')) {
    return (
      <a className="diagram-zoom" href={src} target="_blank" rel="noopener" title="Open the diagram at full size">
        <Img {...props} />
      </a>
    );
  }
  if (src.endsWith('.svg')) {
    return <Img {...props} className={[props.className, 'doc-illustration'].filter(Boolean).join(' ')} />;
  }
  return <Img {...props} />;
}

export default {...MDXComponents, img: DocImage};
