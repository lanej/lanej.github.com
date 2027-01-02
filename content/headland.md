---
title: Headland
layout: sage-midnight
description: A dark color system for reading, writing code, and working in a terminal. Its 34 colors take their names from the Northern California coast.
social_image: sage/social-preview.webp
social_image_alt: Headland lighthouse and wordmark above the Northern California coast at dusk.
families:
  redwood-shade: Midnight is the terminal background. Pine raises a panel above it, and Spruce marks a selection.
  bay-fog: Mist is ordinary terminal text. Snow gives strong labels and the prose on this site a little more contrast.
  understory: Sage picks out links and keywords. Deep Lichen marks strings, and Fern signals success.
  pacific-dusk: Local calls use Cyan. Imported calls use Deep Cyan, with Slate for the module name.
  campfire: Amber signals a warning, Copper calls for attention, and Rose marks an error. Blush highlights a search match.
---
Headland was formerly called Sage Midnight. Twilight colors the sky behind the lighthouse, and Blue and Deep Blue form the sea.

## How code stays readable

Follow a field from its declaration to an initializer and a read. Stone ties all three together. Ash identifies the parameter that supplies the value. Mist keeps local variables quiet. A named type uses Periwinkle, a primitive uses Deep Periwinkle, and a specific variant or Boolean value uses Lavender.

[Compare Rust, Go and TypeScript](/headland/code/#compare) or [inspect the relationship matrix](/headland/code/#relationships). Each pair has a testable target. For example, a Boolean must be close enough to a primitive to suggest a family and far enough from a branch to keep `if` distinct from `true`.

## How the shades work

Five of the 29 base colors have a darker companion. Together, they distinguish related syntax roles while retaining a common hue.

{{< sage-shades >}}

The generator starts with each base color in OKLCH. It lowers lightness by 0.0589, adds 0.0463 to chroma, and rotates hue by 5°. If needed, it raises lightness in steps of 0.0005 until the shade fits sRGB and reaches at least 4.5∶1 contrast on Midnight, Pine, and Spruce.

## Where to use it

The [dotfiles preset](https://lanej.io/dotfiles/design-system/sage/) applies Headland to Neovim, tmux, and Zellij. It also installs native themes for Codex CLI and Claude Code. Codex uses the profile for code and diffs. Claude Code carries it into prompts, status indicators, and transcripts.

[Charmed](https://lanej.io/charmed/foundations.html) uses the same named roles for terminal components, including keyboard focus, selection, and status. On [this site](/writing/), the palette supports long-form reading, code examples, and figures.
