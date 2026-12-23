---
title: Sage Midnight
layout: sage-midnight
description: A dark palette for reading, writing code, and working in a terminal. Its 32 colors take their names from the Northern California coast.
example:
  label: Merge outcome unknown
  action: Reconcile the saved merge operation in Activity.
  source: Publisher’s Attention view
  url: /writing/studio/#publisher-review-has-a-return-address
families:
  redwood-shade: Midnight is the terminal background. Pine raises a panel above it, and Spruce marks a selection.
  bay-fog: Mist is ordinary terminal text. Snow gives strong labels and the prose on this site a little more contrast.
  understory: Sage picks out links and keywords. Lichen marks strings, and Fern signals success.
  pacific-dusk: Local calls use Cyan. Imported calls use Deep Cyan, with Slate for the module name.
  campfire: Amber signals a warning, Copper calls for attention, and Rose marks an error. Blush highlights a search match.
---
## How the shades work

Four of the 28 base colors have a darker companion. In `order.total = 42`, Teal marks the member `total` and Deep Teal marks the number `42`. Deep Cyan marks imported calls, Deep Blue marks constants, and Deep Periwinkle separates enum variants from their types.

The generator starts with each base color in OKLCH. It lowers lightness by 0.0589, adds 0.0463 to chroma, and rotates hue by 5°. If needed, it raises lightness in steps of 0.0005 until the shade fits sRGB and reaches at least 4.5∶1 contrast on Midnight, Pine, and Spruce.

## Where to use it

The [dotfiles preset](https://lanej.io/dotfiles/design-system/sage/) applies Sage Midnight to Neovim, tmux, and Zellij. It also installs native themes for Codex CLI and Claude Code. Codex uses the profile for code and diffs. Claude Code carries it into prompts, status indicators, and transcripts.

[Charmed](https://lanej.io/charmed/foundations.html) uses the same named roles for terminal components, including keyboard focus, selection, and status. On [this site](/writing/), the palette supports long-form reading, code examples, and figures.
