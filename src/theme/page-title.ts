// The title of every page of the site in the browser and in search results.
export function pageTitle(title: string): string {
  const subject = title.startsWith('RMIA') ? 'Reference Model for Integration Architecture' : title;
  return `RMIA - ${subject} - Camel eXchange`;
}
