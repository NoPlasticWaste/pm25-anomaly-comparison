"""Check every article folder in web/ with the same rules as the website's build.

Run from the repository root:
    python scripts/check_web.py               # all articles
    python scripts/check_web.py 02-spatial    # one article
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "web"
BLOCKS = {"section", "references", "metrics", "plotly", "map", "image", "table", "embed"}
NEEDS_SRC = {"plotly", "map", "image", "embed"}
THEMES = {"gis", "animal", "air", "water"}
MB = 1024 * 1024


def strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from strings(v)
    elif isinstance(node, list):
        for v in node:
            yield from strings(v)


def check(web):
    errors, warnings = [], []
    try:
        article = json.loads((web / "article.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, ["article.json is missing"], []
    except json.JSONDecodeError as e:
        return None, [f"article.json is not valid JSON: {e}"], []

    if not str(article.get("title", "")).strip():
        errors.append('article.json needs a "title"')
    if not article.get("slug"):
        warnings.append('no "slug": add the slug of the matching title on vienvlab.com')
    if article.get("theme") not in THEMES:
        warnings.append(f'"theme" should be one of {sorted(THEMES)}')
    if not article.get("blocks"):
        errors.append('article.json needs a non-empty "blocks" list')

    todo = [t for t in strings(article) if t.strip().startswith("TODO")]
    if todo:
        errors.append(f'{len(todo)} "TODO" placeholder(s) left, for example: {todo[0][:60]!r}')

    for i, b in enumerate(article.get("blocks", []), 1):
        kind = b.get("type")
        where = f"block {i} ({kind})"
        if kind not in BLOCKS:
            errors.append(f"{where}: unknown type, use one of {sorted(BLOCKS)}")
            continue
        src = b.get("src")
        if kind in NEEDS_SRC and not src:
            errors.append(f'{where}: needs "src"')
        if kind == "table" and not src and not ("columns" in b and "rows" in b):
            errors.append(f'{where}: needs "src" (CSV) or "columns" + "rows"')
        if src:
            f = (web / src).resolve()
            if web.resolve() not in f.parents:
                errors.append(f"{where}: src must stay inside web/{web.name}/ ({src})")
            elif not f.exists():
                errors.append(f"{where}: file not found: web/{web.name}/{src}")
            elif kind == "plotly" and "data" not in json.loads(f.read_text(encoding="utf-8")):
                errors.append(f"{where}: {src} is not a Plotly figure; export it with fig.write_json()")
            elif kind == "map" and json.loads(f.read_text(encoding="utf-8")).get("type") not in ("FeatureCollection", "Feature"):
                errors.append(f"{where}: {src} is not GeoJSON")

    for f in web.rglob("*"):
        if f.is_file():
            size = f.stat().st_size
            if size > 25 * MB:
                errors.append(f"{f.relative_to(web)} is {size / MB:.1f} MB; Cloudflare refuses files over 25 MB")
            elif size > 5 * MB:
                warnings.append(f"{f.relative_to(web)} is {size / MB:.1f} MB; consider aggregating it")
    return article.get("slug"), errors, warnings


folders = [ROOT / a for a in sys.argv[1:]] or sorted(p for p in ROOT.iterdir() if p.is_dir())
seen, failed = {}, 0
for web in folders:
    if not web.is_dir():
        sys.exit(f"no such article folder: {web}")
    slug, errors, warnings = check(web)
    if slug and slug in seen:
        errors.append(f'slug "{slug}" is also used by web/{seen[slug]}/')
    if slug:
        seen[slug] = web.name
    print(f"web/{web.name}/")
    for w in warnings:
        print("  warning:", w)
    for e in errors:
        print("  error:  ", e)
    print("  ready to publish." if not errors else f"  {len(errors)} error(s).")
    failed += bool(errors)

print(f"\n{len(folders) - failed} of {len(folders)} article(s) ready.")
sys.exit(1 if failed else 0)
