---
title: Sage Midnight
layout: sage-midnight
description: A high-contrast dark color profile for prose, code, and terminal interfaces. Deep green and off-white keep long passages readable. Pale sage picks out links and navigation.
example:
  label: Merge outcome unknown
  action: Reconcile the saved merge operation in Activity.
  source: Publisher’s Attention view
  url: /writing/studio/#publisher-review-has-a-return-address
palette:
  - id: foundation
    title: The everyday palette
    description: Off-white on midnight has a contrast ratio of 16.3 to 1. Keeping that pair for most text leaves room for a few accents to stand out.
    colors:
      - {name: Midnight, token: "--surface", use: Terminal canvas and web panels}
      - {name: Off-white, token: "--text", use: Reading text and strong labels}
      - {name: Sage, token: "--accent", use: Links and navigation}
  - id: accents
    title: When to add color
    description: Amber, copper, and rose carry warnings, attention, and errors. Blue has a narrower role in evidence and syntax. Color just the word, marker, or outline that needs emphasis.
    colors:
      - {name: Amber, token: "--amber", use: A warning or an unresolved question}
      - {name: Copper, token: "--copper", use: Something needs attention}
      - {name: Rose, token: "--rose", use: An error or a conflict}
      - {name: Lavender, token: "--focus-ring", use: The keyboard focus outline}
      - {name: Blue, token: "--blue", use: Evidence in an essay or a keyword in code}
---
## Where to use it

The [dotfiles preset](https://lanej.io/dotfiles/design-system/sage/) applies Sage Midnight to Neovim, tmux, and Zellij. It also installs native themes for Codex CLI and Claude Code. Codex uses the profile for code and diffs. Claude Code carries it into prompts, status indicators, and transcripts.

[Charmed](https://lanej.io/charmed/foundations.html) uses the same named roles for terminal components, including keyboard focus, selection, and status. On [this site](/writing/), the palette supports long-form reading, code examples, and figures.
