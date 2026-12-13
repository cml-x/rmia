// The title of every page of the site in the browser and in search results: the subject first,
// where search results show it, then the name of the model.
export function pageTitle(title: string): string {
  return title.startsWith('RMIA') ? title : `${title} | RMIA`;
}
