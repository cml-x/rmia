export interface FooterLink {
  label: string;
  href: string;
  internal?: boolean;
}

export interface FooterColumn {
  title: string;
  links: FooterLink[];
}

export interface FooterSites {
  www: string;
  blog: string;
  docs: string;
  legal: string;
  app: string;
}

export const FOOTER_TAGLINE = 'RMIA, the Reference Model for Integration Architecture. RMIA Platform implements it.';

export const FOOTER_NOTICE =
  'RMIA is published under CC BY 4.0 and depends on no product. Apache Camel is a trademark of the Apache Software Foundation. Other marks belong to their owners.';

export function footerColumns({www, app, docs, blog}: FooterSites): FooterColumn[] {
  const site = (path: string): string => `${www}${path}`;
  return [
    {
      title: 'RMIA',
      links: [
        {label: 'Model', href: '/model/', internal: true},
        {label: 'Principles', href: '/principles/', internal: true},
        {label: 'Patterns', href: '/patterns/', internal: true},
        {label: 'Naming', href: '/naming/', internal: true},
        {label: 'Case studies', href: '/case-studies/', internal: true},
        {label: 'Reference implementation', href: '/reference-implementation/', internal: true},
        {label: 'AI and agents', href: '/ai-and-agents/', internal: true},
        {label: 'Field notes', href: '/field-notes/', internal: true},
        {label: 'Contributing', href: '/contributing/', internal: true},
      ],
    },
    {
      title: 'RMIA Platform',
      links: [
        {label: 'Platform', href: site('/platform')},
        {label: 'Documentation', href: docs},
        {label: 'Template reference', href: `${docs}/library/templates/`},
        {label: 'Blog', href: blog},
        {label: 'Get started', href: app},
      ],
    },
    {
      title: 'Company',
      links: [
        {label: 'About', href: site('/about')},
        {label: 'Careers', href: site('/careers')},
        {label: 'Partners', href: site('/partners')},
        {label: 'Contact', href: site('/contact')},
      ],
    },
  ];
}

export function footerLegalLinks({legal}: FooterSites): FooterLink[] {
  return [
    {label: 'Privacy', href: `${legal}/privacy-policy`},
    {label: 'Terms', href: `${legal}/terms-of-service`},
    {label: 'Legal', href: `${legal}/legal-notice`},
  ];
}
