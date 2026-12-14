# Flatwater Brewing site

Russ's homebrewing site, built with Astro. It's just a hobby: never add anything that sells, ships, or takes orders.

## How content is organized

- `src/content/beers/{year}/{beer-name}.md` → `/beers/{year}/{beer-name}/`. One file per beer per year.
  - The year is the brew year. A rebrew with a new approach in a later year gets a new file under that year with the same `beer-name`, and the pages link to each other as vintages.
  - Two versions of the same beer in one year: add a number, `sorachi-saison-2.md`.
  - Names in URLs: lowercase, hyphens, no accents or punctuation (Kölsch → kolsch). Drop the year and any `V1`/`V2` from the name; the version goes in the `version` field.
- `src/content/writing/{title}.md` → `/writing/{title}/`. The `/writing/` landing page and the Writing nav link are held back until a few articles exist.
- `/beers/style/{style}/` lists every beer of one style, from each beer's `style` field. Keep style names consistent (same spelling every time) so beers group together.
- Pages and the year, style, and beer list pages are generated from these files. Search (Pagefind) is built automatically by `npm run build`. Nothing needs a hand-kept index.
- The field list and its rules live in `src/content.config.ts`. A wrong or missing required field fails the build on purpose.

## Updating the site

1. **Brew day:** Russ sends a BeerTools Pro `.btp` file and its PDF export. Run `python3 tools/btp_to_beer.py file.btp file.pdf`. It writes the beer page from what the file holds and never overwrites an existing page (`--force` replaces it, which loses any updates and tasting notes already added by hand).
   - It reads: name, brew date (`<b:Date>`), style, batch size, boil time, grains, hops (stage 2 boil, 3 whirlpool, 5 dry hop), extras, planned OG and FG, mash steps, water additions, and yeast from the notes. Lines after the `——` divider in the notes become updates.
   - Yeast: never show the yeast generation ("Gen 2") anywhere on the site. The converter strips it. Set `yeastStrain` to a code from `src/data/yeasts.ts` (it mirrors Russ's Yeast Inventory Google Sheet) so the page links to the lab's product page.
   - The PDF supplies BeerTools' own IBU (Bitterness), SRM (Color), and ABV (Alcohol), which the .btp file doesn't store. PDFs are matched to .btp files by the recipe title on the PDF's first line.
   - Without a PDF, it estimates ABV from OG and FG and SRM with the Morey formula (`srmEstimated: true`), and leaves `ibu` empty. Never calculate IBU.
   - To add PDF numbers to pages that already exist: `python3 tools/btp_to_beer.py file.btp file.pdf --update-stats`. It changes only `abv`, `srm`, `srmEstimated`, and `ibu`.
   - It leaves `packaged` and `status` empty.
   - Set `status: "fermenting"` for a beer brewed in the last few weeks only if Russ confirms it.
2. **Updates:** add to `updates:` as `{"date": "YYYY-MM-DD", "text": "..."}`, using Russ's own words.
3. **Packaging:** set `packaged`. Until a beer has a packaged date or is gone, the page labels FG and ABV as "expected." If Russ gives a measured FG or ABV, replace the recipe values. Set `status: "on-tap"` when he says it's on tap.
4. **Tasting:** from Russ's recording or transcript, write the body of the beer file: about 100 words first (the group's overall take), then `### Aroma`, `### Flavor`, and `### Presentation`. Set `tasting.state: "done"`, `tasting.date`, `tasting.tasters`, `tasting.quote`/`quoteBy`, and `tasting.nextTime`. Use only what was said; never invent a flavor note. Ask Russ before naming a friend or quoting them.
5. **Older beers with no tasting:** set `tasting: {"state": "none"}`.
6. **Gone:** set `status: "gone"`. Never delete a beer page.
7. **Photos:** when Russ sends a photo to resize and compress, commit only the resized `.webp` version. Never commit the full-size original he sends, in any format.
   - Russ says which beer a photo is for. If he doesn't, ask; never guess.
   - Rotate it upright, crop it to a centered square (or toward the side Russ names), resize it to 1040x1040, remove all metadata (including GPS location), and save it as `public/photos/{year}/{beer-name}.webp`:
     `size=$(convert IN -auto-orient -format '%[fx:min(w,h)]' info:) && convert IN -auto-orient -gravity center -crop "${size}x${size}+0+0" +repage -resize 1040x1040 -strip -quality 82 public/photos/{year}/{beer-name}.webp`
     (for another crop, swap `center` for `north`, `south`, `east`, `west`, or a corner like `northwest`).
   - Set `photo: "/photos/{year}/{beer-name}.webp"` in the beer file.
   - Look at the result before committing. If the glass is cut off, crop again.
   - Photos go straight to `main`, with no pull request. Run `npm run build` first, then confirm the Cloudflare build succeeds.

Change nothing that wasn't asked for. Never guess a date, a status, a measurement, or an IBU: leave it empty and ask.

## Working in the repo

- Work on a branch and open a pull request for Russ to review. Don't push to `main` unless he asks. Photos are the exception: they go straight to `main`.
- `npm install`, then `npm run build` must pass before any pull request. `npm run dev` previews at localhost:4321 (search only works after a build: `npm run build && npm run preview`).
- Keep the accessibility work intact: skip link, one `<main>`, visible focus ring, labeled form fields, tables with `th scope`, 44px tap targets, text contrast of 4.5:1 or better. Prairie Rust (`--rust`) is for fills and headlines 24px and up, never small text.
- Check pages at 390px wide as well as desktop. Nothing should scroll sideways.

## Writing style (for any copy on the site)

Plain, warm, first person from Russ. Use the Oxford comma. No "this, not that" phrasing ("a hobby, not a business"): say what it is. Avoid these words and phrases: unlock, transform, revolutionize, future-proof, game-changer, strategic, shift, modern, today's, real (as in "real benefits"), supercharge, harness, leverage, optimize, streamline, fundamental, unleash, enhanced, unprecedented, seamless, powerful, intuitive, comprehensive, tailored, scalable, agile, dynamic, cutting-edge, best-in-class, next-generation, enable, crucial, essential, key, robust, distinct, important, elevate, align, proactive, explicitly, nuanced, innovative, intersection, moreover, "The goal?", "The result?", "the bottom line", thrilled, delve, foster, emphasize.
