---
title: Headland
layout: sage-midnight
description: A dark color system for reading, writing code, and working in a terminal. Its 37 colors take their names from the Northern California coast.
social_image: sage/social-preview.webp
social_image_alt: Headland lighthouse and wordmark above the Northern California coast at dusk.
families:
  redwood-shade: Midnight is the terminal background. Pine raises a panel above it, and Spruce marks a selection.
  bay-fog: Mist is ordinary terminal text. Snow gives strong labels and the prose on this site a little more contrast.
  understory: Green marks local calls and Deep Green marks imported calls. Sage picks out keywords. Deep Lichen marks strings, and Fern signals success.
  pacific-dusk: Cyan marks fields, Cool Violet marks constants, and Slate identifies modules and Rust lifetimes.
  campfire: Amber signals a warning, Copper calls for attention, and Rose marks an error. Blush highlights a search match.
---
Headland was formerly called Sage Midnight. Twilight colors the sky behind the lighthouse, and Blue and Deep Blue form the sea.

## How code stays readable

Follow a field from its declaration to an initializer and a read. Cyan ties all three together. Ash identifies the parameter that supplies the value. Mist keeps local variables quiet. A named type uses Periwinkle, a primitive uses Deep Periwinkle, and a specific variant or Boolean value uses Lavender.

[Compare Rust, Go and TypeScript](/headland/code/#compare) or [inspect the relationship matrix](/headland/code/#relationships). Each pair has a testable target. For example, a Boolean must be close enough to a primitive to suggest a family and far enough from a branch to keep `if` distinct from `true`.

## How the shades work

Six of the 31 base colors have a darker companion. Green and Deep Green distinguish local and imported calls. Cyan and Cool Violet let you follow a field and the constant that initializes it.

{{< sage-shades >}}

The generator starts with each base color in OKLCH. It lowers lightness by 0.0589, adds 0.0463 to chroma, and rotates hue by 5°. If needed, it raises lightness in steps of 0.0005 until the shade fits sRGB and reaches at least 4.5∶1 contrast on Midnight, Pine, and Spruce.

## Where to use it

The [dotfiles preset](https://lanej.io/dotfiles/design-system/sage/) applies Headland to Neovim, tmux, and Zellij. It also installs native themes for Codex CLI and Claude Code. Codex uses the profile for code and diffs. Claude Code carries it into prompts, status indicators, and transcripts.

[Charmed](https://lanej.io/charmed/foundations.html) uses the same named roles for terminal components, including keyboard focus, selection, and status. On [this site](/writing/), the palette supports long-form reading, code examples, and figures.
