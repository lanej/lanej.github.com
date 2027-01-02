#!/usr/bin/env python3
"""Refresh the palette, shared CSS and artwork from pinned Headland sources."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import tomllib
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "lanej/headland"
RELEASE = "034e858bb0bf8deaa9e5a1308bf74e2589d317de"
BRAND_REVISION = RELEASE
EXPORT = "design-system/generated/colors.json"
STYLESHEET = "design-system/generated/sage-midnight.css"
GLYPHS = "design-system/palette-glyphs.toml"
REVIEW = "design-system/generated/syntax-review.json"
INPUT_DIGESTS = {
    "design-system/generated/syntax-review.json": "afa5b02c08dc52432e2f1997e8c8f7794abe2cd8169a533f7c951703e6cb98da",
    "design-system/generated/colors.json": "5178a689789aea0da73a841413d31843277d3273770fa9b5fcfb132c18959603",
    "design-system/generated/sage-midnight.css": "379132caaffeba57724e3a98abc1373ef9d206ac9d5f5a805b851703e679b276",
    "design-system/palette-glyphs.toml": "06ac54ec9a3081c19c5981c64031b21a0adbcd46070c34a5eb2d8524bf1e39a3",
    "brand/headland/artwork/northern-coast.webp": "8c7e619c4b39c83e0eeb02f85fc747ded0c17108f8a79d3c5c0b9f9b693b48f9",
    "brand/headland/artwork/readme-mobile.webp": "26971f2ca10b12ee5ec8c22558dda150f23941f75c274b0ed92a3f66ef6e0fbe",
    "brand/headland/artwork/social-preview.webp": "e1f0895e9561ed2dc5695e7d6763e7539d00fb3c30a2d5f92b5ef851e706e70e",
    "brand/headland/marks/headland-small.svg": "508fa36d5346dfe13ebeda9aa98ab546747636b3a3318b87745872ea807b113e",
    "brand/headland/marks/lockup-dark.svg": "6f47ceffd4884ac982b9321383f3453cee8c2f7e7422c9752dbebfbef5f48ef0",
}

# Prose uses Snow. Terminal text uses Mist. The web-only surfaces stay in site.css.
SITE = {
    "surface": "surface", "text": "text.strong", "text-inverse": "text.inverse",
    "focus-ring": "focus", "accent": "accent", "diff-add": "diff.add",
    "amber": "status.warning", "copper": "status.attention", "rose": "status.error",
}
SYNTAX = ("keyword", "constant", "operator", "type", "module", "function", "string",
          "number", "comment", "escape", "symbol", "annotation")


def read_export(path, checkout, revision=RELEASE):
    if checkout:
        ref = f"refs/tags/{revision}" if revision.startswith("v") else revision
        data = subprocess.check_output(["git", "-C", checkout, "show", f"{ref}:{path}"])
    else:
        url = f"https://raw.githubusercontent.com/{REPOSITORY}/{revision}/{path}"
        with urllib.request.urlopen(url, timeout=30) as response:
            data = response.read()
    if sha256(data).hexdigest() != INPUT_DIGESTS[path]:
        raise ValueError(f"unexpected Headland input for {revision}: {path}")
    return data


def render(colors, glyphs, stylesheet):
    if colors["theme"] != "sage":
        raise ValueError("expected the Headland export")

    def rgb(value):
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
            raise ValueError(f"invalid RGB color {value!r}")
        return value.upper()

    # Hugo sorts map keys. Preserve the author's family and shade order as arrays.
    palette = dict(colors["palette"])
    families = []
    if glyphs.keys() != colors["palette_names"].keys():
        raise ValueError("palette glyph families disagree with color export")
    for family, entries in colors["palette_names"].items():
        swatches = [{"name": name, "hex": rgb(palette.pop(slot))} for slot, name in entries.items()]
        mark = glyphs[family]
        families.append({"name": family, "swatches": swatches,
                         "mark": {"path": mark["path"], "ink": rgb(colors["palette"][mark["ink"]])}})
    if palette:
        raise ValueError(f"unnamed swatches: {sorted(palette)}")

    repository = f"https://github.com/{REPOSITORY}"
    source = f"{repository}/blob/{RELEASE}/{EXPORT}"
    data = {"source": source, "repository": repository, "families": families}
    bindings = SITE | {f"syntax-{name}": f"syntax.{name}" for name in SYNTAX}
    css = ["/* Site-specific aliases for the pinned Headland stylesheet. */", ":root {"]
    for variable, role in bindings.items():
        key = "--sage-role-" + role.replace(".", "-").replace("_", "-")
        expected = rgb(colors["roles"][role])
        if f"{key}: {expected};" not in stylesheet:
            raise ValueError(f"released stylesheet does not match {role}")
        css.append(f"  --{variable}: var({key});")
    if f"--sage-palette-blue: {rgb(colors['palette']['blue'])};" not in stylesheet:
        raise ValueError("released stylesheet does not match Blue")
    css.append("  --blue: var(--sage-palette-blue);")
    css.append("}")
    return {"data/sage.json": json.dumps(data, indent=2) + "\n",
            "assets/css/sage-release.css": stylesheet,
            "assets/css/sage-tokens.css": "\n".join(css) + "\n"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--headland", "--sage-midnight", dest="sage_midnight", type=Path, help="read the pinned palette and artwork from a local checkout")
    parser.add_argument("--check", action="store_true", help="fail if the checked-in output is stale")
    args = parser.parse_args()
    inputs = (json.loads(read_export(EXPORT, args.sage_midnight)),
              tomllib.loads(read_export(GLYPHS, args.sage_midnight).decode()),
              read_export(STYLESHEET, args.sage_midnight).decode())
    outputs = {path: content.encode() for path, content in render(*inputs).items()}
    outputs["data/sage_review.json"] = read_export(REVIEW, args.sage_midnight)
    assets = {"artwork/northern-coast.webp": "northern-coast.webp",
              "artwork/readme-mobile.webp": "readme-mobile.webp",
              "artwork/social-preview.webp": "social-preview.webp",
              "marks/headland-small.svg": "headland-small.svg",
              "marks/lockup-dark.svg": "lockup.svg"}
    for asset, name in assets.items():
        outputs[f"assets/sage/{name}"] = read_export("brand/headland/" + asset, args.sage_midnight, BRAND_REVISION)
    for path, content in outputs.items():
        target = ROOT / path
        if args.check:
            if not target.exists() or target.read_bytes() != content:
                parser.exit(1, f"{path} is stale. Run python3 scripts/sync_sage_palette.py.\n")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)


if __name__ == "__main__":
    main()
