#!/usr/bin/env python3
"""Turn a BeerTools Pro recipe (.btp) into a Flatwater beer page.

Usage:
    python3 tools/btp_to_beer.py recipe.btp [recipe.pdf] [more files ...] [--out src/content/beers] [--force]
    python3 tools/btp_to_beer.py recipe.btp recipe.pdf --update-stats

Give the BeerTools PDF export along with the .btp file when you have it. The .btp
file holds the recipe; the PDF adds BeerTools' own bitterness (IBU), color (SRM),
and alcohol, which the .btp file doesn't store. A PDF is matched to its .btp by the
recipe title on its first line, so the two file names don't have to agree.

--update-stats only refreshes ibu, srm, and abv on pages that already exist.

Each recipe becomes src/content/beers/{year}/{beer-name}.md. The script only
fills in what the file actually holds (recipe, planned gravities, brew date,
mash steps, water additions, yeast, and any log lines). Everything it can't
know (packaged date, status, tasting notes, IBU) is left for a person to add.

An existing page is never overwritten unless --force is given, because the
page may already hold updates and tasting notes that aren't in the .btp file.
"""
import json
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

NS = {"b": "http://www.beertools.com/btp"}

# BeerTools Pro ingredient stages, as they appear in the files.
STAGE_USE = {"0": "Mash", "1": "First wort", "2": "Boil", "3": "Whirlpool", "4": "Primary", "5": "Dry hop"}


def text(el, path, default=""):
    found = el.find(path, NS)
    if found is None or found.text is None:
        return default
    return found.text.strip()


def plain(name):
    """Drop trademark symbols from ingredient names: 'Simcoe®' -> 'Simcoe'."""
    return re.sub(r"\s*[®™]\s*", " ", name).replace("  ", " ").strip()


def num(el, path):
    """A <Text>/<Value>/<Unit> triple: returns (display text, value, unit)."""
    node = el.find(path, NS)
    if node is None:
        return None, None, None
    shown = text(node, "b:Text")
    try:
        value = float(text(node, "b:Value", "nan"))
    except ValueError:
        value = None
    return shown, value, text(node, "b:Unit")


def slugify(name):
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s


def clean_name(recipe_name, year):
    """'2026 Westie IPA V1' -> 'Westie IPA'. The year lives in the URL and the
    version number is a note on the page, so neither goes in the name."""
    name = re.sub(rf"^\s*{year}\s+", "", recipe_name).strip()
    version = None
    m = re.search(r"\s+(V\d+)$", name, re.I)
    if m:
        version = m.group(1).upper()
        name = name[: m.start()].strip()
    return name, version


def ingredient_amount(el):
    shown, value, unit = num(el, "b:Quantity")
    return {"amount": float(shown) if shown and re.fullmatch(r"[\d.]+", shown) else value, "unit": unit}


def parse_notes(notes):
    """Split the free-text notes into mash steps, water additions, yeast, and log lines."""
    before, _, after = notes.partition("——")
    mash, water, yeast = [], [], None
    for raw in before.splitlines():
        line = raw.strip()
        if not line or line.lower().startswith(("heat ", "follow")):
            continue
        temp = re.match(r"^(\d{2,3})\s*º\s*(?:for|-|–)?\s*(\d+)\s*min", line)
        deco = re.search(r"decoction", line, re.I)
        if temp:
            mash.append({"temp": int(temp.group(1)), "minutes": int(temp.group(2))})
        elif deco:
            mins = re.search(r"(\d+)\s*min", line)
            mash.append({"step": "Decoction", "minutes": int(mins.group(1)) if mins else None})
        elif line.lower().startswith("add "):
            water.append(line.rstrip("."))
        else:
            # the remaining line is the yeast and generation; the site leaves generation out
            yeast = re.sub(r"\s*-?\s*\bgen(eration)?\s*\d+\b", "", line, flags=re.I).rstrip(" -")
    log = [l.strip() for l in after.splitlines() if l.strip()]
    return mash, water, yeast, log, before


def pdf_stats(pdf_path):
    """Read the recipe title and BeerTools' calculated numbers from its PDF export."""
    import shutil
    import subprocess
    if shutil.which("pdftotext"):
        raw = subprocess.run(["pdftotext", "-layout", str(pdf_path), "-"], capture_output=True, text=True).stdout
    else:
        from pypdf import PdfReader  # pip install pypdf
        raw = "\n".join(page.extract_text() or "" for page in PdfReader(str(pdf_path)).pages)
    lines = [l.strip() for l in raw.splitlines() if l.strip()]
    found = {"title": lines[0] if lines else ""}
    for key, pattern in {"srm": r"Color:\s*([\d.]+)\s*SRM", "abv": r"Alcohol:\s*([\d.]+)%", "ibu": r"Bitterness:\s*([\d.]+)"}.items():
        m = re.search(pattern, raw)
        if m:
            found[key] = float(m.group(1))
    return found


def morey_srm(grains, gallons):
    mcu = 0.0
    for g in grains:
        lb = g["amount"] / 16 if g["unit"] == "oz" else g["amount"]
        mcu += lb * g["_lovibond"]
    return round(1.4922 * (mcu / gallons) ** 0.6859, 1) if gallons else None


def convert(path, stats=None):
    root = ET.parse(path).getroot()
    recipe_name = text(root, "b:Name")
    brewed = text(root, "b:Date")
    year = brewed[:4]
    name, version = clean_name(recipe_name, year)
    # When the file name and the recipe title disagree on the version, the file name wins.
    from_file = re.search(r"[_\s-](V\d+)\.btp$", Path(path).name, re.I)
    if from_file:
        version = from_file.group(1).upper()

    grains, hops, other = [], [], []
    for g in root.findall("b:Ingredients/b:Grain", NS):
        item = {"name": plain(text(g, "b:Name")), **ingredient_amount(g)}
        supplier = plain(text(g, "b:Supplier"))
        if supplier:
            item["supplier"] = supplier
        _, lov, _ = num(g, "b:Color")
        item["_lovibond"] = lov or 0
        grains.append(item)
    for h in root.findall("b:Ingredients/b:Hop", NS):
        shown, _, unit = num(h, "b:Duration")
        stage = text(h, "b:Stage")
        item = {"name": plain(re.sub(r"\s*\(?\b20\d\d\)?$|\s*-\s*20\d\d$", "", text(h, "b:Name"))),
                **ingredient_amount(h), "use": STAGE_USE.get(stage, "Boil")}
        if shown and STAGE_USE.get(stage) != "Dry hop":
            item["minutes"] = float(shown) if "." in shown else int(shown)
        alpha = text(h, "b:Alpha/b:Text")
        if alpha:
            item["alpha"] = alpha
        hops.append(item)
    for s in root.findall("b:Ingredients/b:Special", NS):
        shown, _, _ = num(s, "b:Duration")
        stage = text(s, "b:Stage")
        item = {"name": text(s, "b:Name"), **ingredient_amount(s), "use": STAGE_USE.get(stage, "Boil")}
        if shown:
            item["minutes"] = int(float(shown))
        other.append(item)

    _, og, _ = num(root, "b:OGReading")
    _, fg, _ = num(root, "b:TGReading")
    _, gallons, _ = num(root, "b:FinalVolume")
    _, boil_hr, _ = num(root, "b:BoilDuration")
    mash, water, yeast, log, _ = parse_notes(text(root, "b:Notes"))

    srm = morey_srm(grains, gallons)
    for g in grains:
        del g["_lovibond"]
    total_lb = sum(g["amount"] / 16 if g["unit"] == "oz" else g["amount"] for g in grains)
    for g in grains:
        lb = g["amount"] / 16 if g["unit"] == "oz" else g["amount"]
        g["share"] = round(100 * lb / total_lb, 1) if total_lb else None

    style = text(root, "b:Style/b:Subcategory") or text(root, "b:Style/b:Category")
    data = {
        "name": name,
        "recipeName": recipe_name,
        **({"version": version} if version else {}),
        "style": style,
        "styleGuide": " ".join(x for x in [text(root, "b:Style/b:Guide"),
                                            text(root, "b:Style/b:CategoryNumber") + text(root, "b:Style/b:StyleLetter")] if x),
        "brewed": brewed,
        "packaged": None,
        "status": None,
        "batchGallons": round(gallons, 2) if gallons else None,
        "boilMinutes": round(boil_hr * 60) if boil_hr else None,
        "og": round(og, 3) if og else None,
        "fg": round(fg, 3) if fg else None,
        "abv": stats["abv"] if stats and "abv" in stats else (round((og - fg) * 131.25, 1) if og and fg else None),
        "srm": stats["srm"] if stats and "srm" in stats else srm,
        "srmEstimated": not (stats and "srm" in stats),
        "ibu": stats.get("ibu") if stats else None,
        "grains": grains,
        "hops": hops,
        "yeast": yeast,
        "other": other,
        "mash": mash,
        "water": water,
        "updates": [{"text": l} for l in log],
        "tasting": {"state": "pending"},
    }
    return year, slugify(name), data


def to_yaml(data):
    """Frontmatter as YAML. JSON values are valid YAML, which keeps this dependency-free."""
    lines = ["---"]
    for key, value in data.items():
        if isinstance(value, list) and value:
            lines.append(f"{key}:")
            for item in value:
                lines.append(f"  - {json.dumps(item, ensure_ascii=False)}")
        else:
            lines.append(f"{key}: {json.dumps(value, ensure_ascii=False)}")
    lines.append("---")
    return "\n".join(lines) + "\n"


def main(argv):
    out = Path("src/content/beers")
    if "--out" in argv:
        out = Path(argv[argv.index("--out") + 1])
    force = "--force" in argv
    update_stats = "--update-stats" in argv
    paths = [a for a in argv if not a.startswith("--") and a != str(out)]
    btps = [p for p in paths if p.lower().endswith(".btp")]
    pdfs = {pdf_stats(p)["title"]: pdf_stats(p) for p in paths if p.lower().endswith(".pdf")}

    for f in btps:
        recipe_name = text(ET.parse(f).getroot(), "b:Name")
        stats = pdfs.get(recipe_name)
        year, slug, data = convert(f, stats)
        target = out / year / f"{slug}.md"
        note = "with PDF numbers" if stats else "no PDF: IBU empty, SRM estimated"

        if update_stats:
            if not target.exists():
                print(f"skip   {target} (no page yet)")
                continue
            page = target.read_text()
            for key in ("abv", "srm", "srmEstimated", "ibu"):
                line = f"{key}: {json.dumps(data[key])}"
                if re.search(rf"^{key}: .*$", page, re.M):
                    page = re.sub(rf"^{key}: .*$", line, page, count=1, flags=re.M)
                else:
                    page = page.replace("\nibu:", f"\n{line}\nibu:", 1) if key != "ibu" else page
            target.write_text(page)
            print(f"stats  {target}  ({note})")
            continue

        if target.exists() and not force:
            print(f"skip   {target} (exists; use --force to replace, or --update-stats)")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        body = ("\n<!-- Tasting write-up goes here once the tasting session happens: "
                "a ~100-word summary, then ### Aroma, ### Flavor, and ### Presentation. -->\n")
        target.write_text(to_yaml(data) + body)
        print(f"wrote  {target}  ({data['name']}, brewed {data['brewed']}, {note})")

    unmatched = set(pdfs) - {text(ET.parse(f).getroot(), "b:Name") for f in btps}
    for title in unmatched:
        print(f"note   PDF '{title}' matched no .btp file")


if __name__ == "__main__":
    main(sys.argv[1:])
