import { getCollection, type CollectionEntry } from 'astro:content';

export type Beer = CollectionEntry<'beers'>;

/** "2026/westie-ipa" -> { year: "2026", slug: "westie-ipa" } */
export function parts(beer: Beer) {
  const [year, slug] = beer.id.split('/');
  return { year, slug };
}

export function beerUrl(beer: Beer) {
  const { year, slug } = parts(beer);
  return `/beers/${year}/${slug}/`;
}

/** All beers, newest year first, then newest brew day. Beers with no recorded brew date go after the dated ones in their year. */
export async function allBeers() {
  const beers = await getCollection('beers');
  return beers.sort(
    (a, b) =>
      parts(b).year.localeCompare(parts(a).year) ||
      (b.data.brewed?.valueOf() ?? -Infinity) - (a.data.brewed?.valueOf() ?? -Infinity) ||
      a.data.name.localeCompare(b.data.name),
  );
}

export async function years() {
  const beers = await allBeers();
  return [...new Set(beers.map((b) => parts(b).year))].sort().reverse();
}

/** "German Pils" -> "german-pils", "Märzen" -> "marzen" */
export function styleSlug(style: string) {
  return style.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-zA-Z0-9]+/g, '-').replace(/^-|-$/g, '').toLowerCase();
}

export function styleUrl(style: string) {
  return `/beers/style/${styleSlug(style)}/`;
}

/** Every style brewed, alphabetical, with how many beers each has. */
export async function styles() {
  const counts = new Map<string, number>();
  for (const b of await allBeers()) counts.set(b.data.style, (counts.get(b.data.style) ?? 0) + 1);
  return [...counts].map(([name, count]) => ({ name, count, url: styleUrl(name) })).sort((a, b) => a.name.localeCompare(b.name));
}

export const statusLabel = { fermenting: 'Fermenting', 'on-tap': 'On tap', gone: 'Gone' } as const;

export function formatDate(date: Date | null | undefined) {
  if (!date) return null;
  return date.toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric', timeZone: 'UTC' });
}

export function formatShortDate(date: Date | null | undefined) {
  if (!date) return null;
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', timeZone: 'UTC' });
}

// ABV shows one place after the decimal (7.19 → 7.2). The beer files keep BeerTools' full number.
export function abv(value: number | null | undefined) {
  return value ? value.toFixed(1) : null;
}

// SRM shows one place after the decimal too (6.87 → 6.9).
export function srm(value: number | null | undefined) {
  return value ? value.toFixed(1) : null;
}

export function gravity(value: number | null | undefined) {
  return value ? value.toFixed(3) : null;
}

export function qty(amount: number, unit: string) {
  const n = Number.isInteger(amount) ? String(amount) : String(Number(amount.toFixed(2)));
  return `${n} ${unit}`;
}

/** Picks one of the sunset drawings for a beer, so neighbouring cards differ. */
export function artVariant(beer: Beer) {
  let h = 0;
  for (const c of beer.id) h = (h * 31 + c.charCodeAt(0)) >>> 0;
  return h % 3;
}
