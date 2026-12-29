# Development and deployment

Start with [AGENTS.md](../AGENTS.md) for editing constraints and
[STYLE.md](../STYLE.md) for the visual contract. Edit source, never generated
`public/`. Keep one publishing path.

## Headland

The palette page and shared CSS use the same [Headland release](https://github.com/lanej/sage-midnight/releases) as Charmed and dotfiles. To update them, change `RELEASE` in `scripts/sync_sage_palette.py` and run `python3 scripts/sync_sage_palette.py`. Commit `data/sage.json`, `assets/css/sage-release.css`, and `assets/css/sage-tokens.css`. Pull requests run the same command with `--check` to detect drift.

The [coastal illustration and logo](https://github.com/lanej/sage-midnight/tree/main/brand/headland) have a separate pin, `BRAND_REVISION`, in the same script. To update them, set it to the full commit SHA, run the sync and commit `assets/sage/`. The wordmark uses outlines from [DM Sans](https://github.com/lanej/sage-midnight/blob/main/brand/headland/licenses/DM-Sans-OFL.txt).

Use `--headland /path/to/headland` for a local checkout containing both the pinned tag and artwork commit. Hugo reads only the checked-in files.

## Build and verify

The commands below use the Linux x86-64 Hugo installer. On other platforms,
install the version in [`.hugo-version`](../.hugo-version) and set
`HUGO_BIN` to its absolute path, for example
`export HUGO_BIN="$(command -v hugo)"`, instead of running the installer.
Python 3.11+ is required; Node 22+ is only needed for development checks.

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r scripts/requirements.txt
python -m playwright install --with-deps chromium webkit
bash scripts/install-hugo.sh
bash scripts/build.sh
python scripts/test-writing.py
bash scripts/install-viewrule.sh
python scripts/viewrule.py install-browser
python -m http.server 8765 --bind 127.0.0.1 --directory public &
python scripts/verify.py --engines chromium,webkit
python scripts/viewrule.py check
```

The build runs Hugo and source/unlisted-content checks. Writing tests use
disposable fixtures, never deployed content. For UI changes, follow the
[Viewrule guide](viewrule.md) for rules, affected-page selection, reports, and
measurement limits; use `check --all` for a full audit. Inspect screenshots as
well as check results.

## Rust highlighting

Rust fences use the pinned Tree-sitter Rust grammar at build time. Types,
constructors, calls, parameters, and fields get distinct roles; this does not
resolve names like a compiler. The palette lives in
`data/syntax/palette.json` and the shared code styles in `assets/css/syntax.css`.

After editing Rust snippets or the palette, run:

```sh
python3 scripts/rust-highlighting.py --write
bash scripts/build.sh
```

Commit `data/syntax/rust.json` with the source change. The build verifies this
generated cache, and the render hook refuses a missing snippet. That keeps the
normal build and trusted Hugo-only PR previews consistent. No highlighting
JavaScript or parser is delivered to readers. Inline token colors preserve RSS;
the shared stylesheet supplies print and keyboard-scroll behavior.

## Source map

| Location | Purpose |
| --- | --- |
| `content/` | Public pages and approved article bundles |
| `drafts/` | Gitignored local writing, excluded from production |
| `data/` | Selected work, contribution records, and other structured content |
| `layouts/` | Shared templates, shortcodes, metadata, and RSS |
| `assets/` | CSS, JavaScript, source images, and fingerprinted icons |
| `static/` | Files served directly, including `CNAME` and fallback icons |
| `scripts/` | Authoring, builds, verification, and asset maintenance |
| `.github/workflows/` | CI, page previews, audits, and deployment |

See [labs and activity](labs-and-activity.md) for project and contribution updates,
and [publishing](publishing.md) for article assets and metadata.

### Portraits and icons

Use the approved photograph at `assets/images/josh-lane.webp`; never generate or
retouch it. Hugo creates responsive portraits and the downloadable JPEG.

After an approved icon-source change, rebuild with ImageMagick 6 or 7:

```sh
bash scripts/build-icons.sh
```

Keep the touch-icon copies in `assets/icons/` and `static/apple-touch-icon.png`
in sync. The opaque dark-green root tile is Safari's fallback; standalone project
repositories should still declare their own icons explicitly.

## Deployment

### Wirelit documentation

The same Pages bundle serves Wirelit's Starlight documentation at
`https://lanej.io/wirelit/`. After `bash scripts/build.sh`, run
`bash scripts/build-wirelit.sh` to assemble it locally using Node 24.
The builder fetches the exact commit in `.wirelit-version`, installs its locked
dependencies, compiles the complex sample, and runs the built Wirelit CLI to
generate the reference before building Starlight. Astro receives the custom
domain through `--site`; the project supplies its `/wirelit/` base path.

The builder validates canonical URLs, internal links, anchors, assets, and search,
then writes `public/wirelit/build.json`. Deployment checks every published file
against those hashes, independently of the Hugo manifest. To update the docs,
replace `.wirelit-version` with a reviewed full commit SHA and open a website PR.
The website remains the only publisher; no separate Wirelit Pages setting is
required. Hugo's clean build removes the old mount before it is reassembled.

### Zellij client documentation

The same GitHub Pages bundle serves [zellij-client.nvim](https://lanej.io/zellij-client.nvim/). Its Starlight source lives in the library repository. `.zellij-client-version` pins the full source commit; `bash scripts/build-zellij-client.sh` fetches that commit, installs the website lockfile and assembles its built output after the Hugo build. It validates the base path, canonical URLs, local assets, anchors and search before recording file hashes in `public/zellij-client.nvim/build.json`.

Update the pin through a website PR after reviewing a documentation revision. The existing preview workflow captures the overview and client API at mobile and desktop sizes. Deployment verifies every project file against the tested manifest and checks the rendered pages on lanej.io. The website remains the only Pages publisher; the library's docs workflow checks its build without deploying separately.

### Easy UI pull request Storybooks

Each open same-repository `lanej/easy-ui` PR is served at
`https://lanej.io/previews/easy-ui/pr-<number>/storybook/`. Preserved PR numbers in
`data/easy-ui-previews.json` keep selected previews available after closure.

Website-only PRs run the preview-tool unit tests but skip Storybook builds and
Storybook browser verification. Changes to the preview builder, retained PRs or
Pages workflow exercise the assembly pipeline. Superseded website PR runs cancel;
production publishing remains serialized.

On a full production run, discover the desired exact Easy UI head SHAs, then
restore the latest matching artifact from a successful master Pages workflow.
The artifact name contains a build recipe hash (builder source, resolved Node/npm
versions, OS and architecture) and run attempt. The Easy UI SHA pins its lockfile
and build configuration. Every retained Storybook file is hash-checked before
reuse; nothing is restored from PR artifacts. Expired or missing artifacts cause
a cold build, not a fallback to a different revision. New SHAs are built in two
isolated parallel workers, with a shared npm download cache; duplicate SHAs
build only once. Removed PRs are omitted during fresh assembly. A failed build
or corrupt artifact fails the job. Logs include the revision hit/miss counts and
elapsed assembly time. Successful production runs retain the verified bundle
for up to 90 days, refreshing its retention on each full build.

New builds and relocated previews get local browser checks; all deployed
previews still get live revision, entry-point digest and mobile/desktop browser
checks before the deployment is reported as verified. The
`live-domain-verification-<attempt>` artifact retains screenshots and the revision
report. A manual full `pages.yml` run on `master` refreshes Easy UI previews.
The 45-minute build budget accommodates a cold rebuild; warm runs do not rerun
npm installs or Storybook builds for unchanged revisions.

### Website deployment

Website PRs have browsable GitHub Pages snapshots under
`https://lanej.io/previews/site/pr-<number>/`. The description links directly to
the changed essay or page after deployment verification. These are complete Hugo
snapshots with relative navigation, isolated assets, a source revision marker,
and `noindex, nofollow`; the canonical website and its discovery surfaces retain
their published content.

Successful owned PR builds request a refresh from a trusted default-branch
dispatcher. The dispatcher does not check out PR code or consume its artifacts.
A manual `pages.yml` dispatch on `master` with `preview_refresh=true` requests
the same refresh. Preview-only refreshes reuse the currently published,
hash-verified site bundle instead of rebuilding Wirelit and Easy UI Storybooks.
PR checks and master pushes always run the complete build, including tooling-only
changes. Both modes use the same serialized Pages publisher. The retained
production artifact lasts 14 days. The publisher runs a full build if the live
revision differs from master or its bundle is unavailable. Each preview is pinned to
its PR head, and a broken unrelated draft is isolated. Forks are excluded. Closed
PRs are removed at the next refresh or default-branch deployment.

The publisher uses pinned Hugo without executing PR scripts or forwarding Actions
credentials to the preview build. It verifies deployed bytes and mobile/desktop
rendering before updating the `site-preview` block in each PR description. Preserve
that block and the separate screenshot-preview markers during description edits.

PR descriptions receive a **Page previews** section with affected pages at 390px
mobile and 1440px desktop widths, collapsed by default. Only pages whose rendered
HTML or referenced assets differ from the PR base are included. Source dependency
selection uses committed changes; routine CI activity refreshes and unchanged
pages selected for verification do not add previews. Offline draft-only edits
need no screenshots. Preserve its HTML markers when editing the
description. Previews use immutable URLs on `pr-previews/<number>` branches, not
website source. Fork PRs provide the `pr-page-previews-<attempt>` artifact instead.

Merging into `master` builds and tests one Pages artifact, deploys that exact
artifact, then verifies `https://lanej.io/`. Artifact names include the producing
job's run attempt; deploy-only retries use that job's retained output rather than
selecting an older or ambiguous artifact. A rerun from an outdated master
revision cannot publish. Production checks wait for the
expected revision, compare response hashes with the tested artifact, decode
images, and capture desktop/mobile screenshots. Inspect the
`live-domain-verification-<attempt>` artifact. A successful deploy alone is not verification.

GitHub Pages should use GitHub Actions as its source. The workflow includes a
legacy-publisher sequencing safeguard; retain it until the Pages source setting
has been confirmed. Keep the root `CNAME` marker equal to `static/CNAME`, and do
not maintain generated root HTML separately.

To recheck production, download the same run's `site-bundle-<attempt>` into `public/`, then:

```sh
python scripts/verify.py --url https://lanej.io/ --output artifacts/live --engines chromium,webkit
```

Rollback by reverting the relevant merge through the same workflow. When updating
Hugo, change `.hugo-version` and the version/checksum in `scripts/install-hugo.sh`
together, then rerun verification. Keep Actions pinned as well.


Local verification and PR previews include rendered unlisted essay bundles through
`scripts/verification_pages.py`. This inventory stays separate from the public
build manifest, feeds, and discovery surfaces. Shared essay geometry rules must
include new essays and their print/enlarged states.
