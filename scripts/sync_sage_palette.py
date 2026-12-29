#!/usr/bin/env python3
"""Refresh the palette, shared CSS and artwork from pinned Headland sources."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import tomllib
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "lanej/sage-midnight"
RENAMED_REPOSITORY = "lanej/headland"
RELEASE = "e1902444df5bc55fbb1a6f4a7e621fa841d1c359"
BRAND_REVISION = RELEASE
EXPORT = "design-system/generated/colors.json"
STYLESHEET = "design-system/generated/sage-midnight.css"
GLYPHS = "design-system/palette-glyphs.toml"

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
        ref = f"refs/tags/{RELEASE}" if revision == RELEASE and revision.startswith("v") else revision
        return subprocess.check_output(["git", "-C", checkout, "show", f"{ref}:{path}"])
    for repository in (REPOSITORY, RENAMED_REPOSITORY):
        try:
            with urllib.request.urlopen(f"https://raw.githubusercontent.com/{repository}/{revision}/{path}",
                                        timeout=30) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code != 404 or repository == RENAMED_REPOSITORY:
                raise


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

    source = f"https://github.com/{REPOSITORY}/blob/{RELEASE}/{EXPORT}"
    data = {"source": source, "families": families}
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
