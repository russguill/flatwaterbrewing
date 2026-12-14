import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';
import { yeasts } from './data/yeasts';

const amount = { amount: z.number(), unit: z.string() };

const beers = defineCollection({
  // One file per beer per year: src/content/beers/2026/westie-ipa.md -> /beers/2026/westie-ipa/
  loader: glob({ pattern: '**/*.md', base: './src/content/beers' }),
  schema: z.object({
    name: z.string(),
    recipeName: z.string().optional(),
    version: z.string().optional(),
    style: z.string(),
    styleGuide: z.string().optional(),
    description: z.string().optional(),
    approach: z.string().optional(),
    photo: z.string().optional(),
    // Where the short, wide card crop of the photo centres, as CSS object-position (e.g. "50% 30%").
    photoPosition: z.string().optional(),
    // Null when the brew date wasn't recorded. The folder year still places the beer.
    brewed: z.coerce.date().nullable().default(null),
    packaged: z.coerce.date().nullable().default(null),
    // Left empty until we know. Only an explicit status shows on the site.
    status: z.enum(['fermenting', 'on-tap', 'gone']).nullable().default(null),
    batchGallons: z.number().nullable().optional(),
    boilMinutes: z.number().nullable().optional(),
    og: z.number().nullable().optional(),
    fg: z.number().nullable().optional(),
    abv: z.number().nullable().optional(),
    srm: z.number().nullable().optional(),
    // True only when the converter had no BeerTools PDF and worked SRM out itself.
    srmEstimated: z.boolean().default(false),
    ibu: z.number().nullable().optional(),
    grains: z.array(z.object({ name: z.string(), supplier: z.string().optional(), share: z.number().nullable().optional(), ...amount })).default([]),
    hops: z.array(z.object({ name: z.string(), use: z.string(), minutes: z.number().optional(), alpha: z.string().optional(), ...amount })).default([]),
    yeast: z.string().nullable().optional(),
    // Strain code from src/data/yeasts.ts (e.g. "WLP833"). When set, the page shows the lab's product name and links to it.
    yeastStrain: z.enum(Object.keys(yeasts) as [string, ...string[]]).optional(),
    // How many times this yeast has been repitched (Gen 1 = fresh pack). Leave empty if unknown.
    yeastGeneration: z.number().int().positive().optional(),
    // Russ's own fermentation notes for the yeast, shown under the strain link.
    yeastNotes: z.string().optional(),
    other: z.array(z.object({ name: z.string(), use: z.string().optional(), minutes: z.number().optional(), ...amount })).default([]),
    mash: z.array(z.object({ temp: z.number().optional(), step: z.string().optional(), minutes: z.number().nullable().optional() })).default([]),
    water: z.array(z.string()).default([]),
    updates: z.array(z.object({ date: z.coerce.date().optional(), label: z.string().optional(), text: z.string() })).default([]),
    tasting: z
      .object({
        // pending: not tasted yet. done: write-up is in the body. none: older beer, no notes.
        state: z.enum(['pending', 'done', 'none']),
        date: z.coerce.date().optional(),
        tasters: z.array(z.string()).default([]),
        quote: z.string().optional(),
        quoteBy: z.string().optional(),
        nextTime: z.array(z.string()).default([]),
      })
      .default({ state: 'pending', tasters: [], nextTime: [] }),
  }),
});

const writing = defineCollection({
  // Single articles can go live at /writing/{title}/. The /writing/ landing page waits for a later version.
  loader: glob({ pattern: '**/*.md', base: './src/content/writing' }),
  schema: z.object({
    title: z.string(),
    date: z.coerce.date(),
    topic: z.enum(['Ingredient', 'Process']),
    summary: z.string(),
    beers: z.array(z.string()).default([]),
    draft: z.boolean().default(false),
  }),
});

export const collections = { beers, writing };
