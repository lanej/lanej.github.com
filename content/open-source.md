---
title: Open source
description: The tools I build and use, my public GitHub activity, and selected contributions to other projects.
sections:
  - title: Dotfiles
    id: dotfiles
    logo: /logos/projects/dotfiles.png
  - title: zellij-client.nvim
    id: zellij-client
    logo: /logos/projects/zellij-client.svg
  - title: Viewrule
    id: viewrule
    logo: /logos/projects/viewrule.png
  - title: Wirelit
    id: wirelit
    logo: /logos/projects/wirelit.svg
  - title: GitHub activity
    id: github-activity
  - title: Contributions
    id: open-source
---
Open source is part of my day-to-day work: maintaining my own tools, trying them in practice, and contributing improvements upstream. Early experiments and visualizations live in [Labs](/labs/).

{{< project-header id="dotfiles" title="Dotfiles" status="Actively maintained" description="My everyday development environment" >}}

My largest ongoing personal open-source project is the environment I work in. These dotfiles bring together Neovim, tmux, zsh, terminal tools, and coding-agent configuration across macOS and Linux.

I keep improving the small things that shape a working day: finding information, moving between sessions, carrying configuration between machines, and giving agents consistent instructions. A Makefile installs the configuration and converges the tools toward the setup I use.

This is an opinionated personal environment. Read the installation steps and scripts before applying it to your own machine.

[Documentation](https://lanej.github.io/dotfiles/) · [Installation guide](https://lanej.github.io/dotfiles/reference/install/) · [Source on GitHub](https://github.com/lanej/dotfiles)

[How my Studio tools fit together](/writing/studio/) explains the roles behind planning, agent execution, Neovim editing, worktrees, and GitHub review.

{{< project-header id="zellij-client" title="zellij-client.nvim" status="Early release" description="Native Zellij actions from Neovim" >}}

A Lua client for sending Zellij actions over Unix sockets, with the full generated protobuf contract. I extracted it from my dotfiles so other Neovim integrations can reuse the transport while keeping their own session discovery and navigation policy.

Requests are asynchronous and do not start a process for each action. Cancellation and timeouts preserve uncertain outcomes; the client never automatically replays a mutation. Compatibility is pinned to the Zellij runtime revision documented by the package.

[Client documentation](https://lanej.io/zellij-client.nvim/) · [Source and installation](https://github.com/lanej/zellij-client.nvim)

{{< project-header id="viewrule" title="Viewrule" status="Experimental" description="Used on this website" >}}

How do you give a coding agent useful design boundaries—and check whether its UI stays within them?

Viewrule combines written design rules with executable browser checks for layout, density, context, and accessibility. It captures both page overviews and native-scale detail so large screens do not conceal small defects. Agents receive findings tied to the rules; human feedback helps refine the constraints.

It includes a CLI and a Claude Code plugin. This website uses it to check its rendered pages. Passing those checks means the configured constraints passed; it does not establish that a design is good or automate every accessibility judgment.

[Source and installation](https://github.com/lanej/viewrule) · [Releases](https://github.com/lanej/viewrule/releases) · [Why feedback matters](/writing/close-the-loop/)

{{< project-header id="wirelit" title="Wirelit" status="Early release" description="Connect API documentation from Protobuf" >}}

Wirelit generates an API reference that documents the typed RPC contract and its HTTP/JSON representation together. Protobuf descriptors supply the service signatures, linked message types, field details, and comments; curated examples show the actual wire format.

The output is ordinary MDX for Astro Starlight. Generated reference pages sit alongside authored application guides, sharing navigation, search, and styling. Wirelit's own documentation demonstrates this with a complex sample schema and executable curl, TypeScript, and Go examples.

All four RPC shapes have reference pages; runnable examples currently cover unary and server-streaming methods.

[Documentation and live example](https://lanej.io/wirelit/) · [Source and installation](https://github.com/lanej/wirelit) · [Sample schema](https://github.com/lanej/wirelit/blob/main/examples/proto/shipping/v1/shipping.proto)

## GitHub activity {#github-activity}

{{< github-activity >}}
