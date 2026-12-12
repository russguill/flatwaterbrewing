# Flatwater Brewing

The website for Flatwater Brewing, a homebrew hobby in Lincoln, Nebraska. Not a business; nothing here is for sale.

Built with [Astro](https://astro.build) and searchable with [Pagefind](https://pagefind.app).

## Run it

```sh
npm install
npm run dev       # preview at http://localhost:4321
npm run build     # builds the site into dist/ and the search index
npm run preview   # serve the built site, search included
```

## Add a beer

```sh
python3 tools/btp_to_beer.py path/to/recipe.btp
```

That turns a BeerTools Pro recipe into `src/content/beers/{year}/{beer-name}.md`. Fill in the packaged date, status, and tasting notes as they happen. `CLAUDE.md` has the full process.

## Deploy

Any static host works. On Cloudflare Pages: build command `npm run build`, output directory `dist`.
