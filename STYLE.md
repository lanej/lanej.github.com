# Style

This document defines the shared visual language of the site. `WRITING.md` governs how ideas are expressed; this file governs how they are presented.

All essays use the shared Socrates-derived format: the site system sans-serif, numbered chapters, accent callouts, and responsive diagram panels. The home and work pages keep their own layouts. Essays do not have separate visual identities.

When a new page needs a new treatment, extend the system deliberately. Do not create a one-off visual language for the page.

## Principles

1. **Content establishes hierarchy.** Typography, spacing, rules, and layout should make structure visible without decorating it.
2. **One essay format.** Share typography, chapter hierarchy, callouts, diagrams, and article chrome across the complete writing corpus.
3. **Restraint is the default.** The dark field, muted copy, pale green accent, thin rules, and generous whitespace already provide identity. Add another treatment only when it carries meaning.
4. **Mobile is a first-class composition.** Responsive work is not shrinking the desktop layout. Important relationships must remain legible and intentional at phone widths.
5. **Accessibility is part of the design.** Keyboard targets, focus states, readable contrast, semantic structure, and non-color cues are invariants.
6. **Presentation should survive the content.** A longer title, denser paragraph, extra citation, or narrower viewport must not produce clipping, overlap, or horizontal overflow.

## Canonical tokens

[Headland](/headland/) is a dark color profile for prose, code, and terminal interfaces. The [palette sync](docs/development.md#headland) maps the canonical roles to `assets/css/sage-tokens.css`. Web prose uses Snow (`--text`), panels use Midnight (`--surface`), and keyboard focus uses Lavender (`--focus-ring`). The page background, quieter reading text, fine rules, secondary accents and raised and hover surfaces are web-specific values in `assets/css/site.css`. The site width is `--max` (1120px) and the reading column is `--copy` (680px).

Use these variables rather than introducing nearby colors or widths locally. A specialized component may need an additional surface or interaction color, but it should derive from the same palette and be reusable if the pattern recurs.

Sage green anchors links and navigation. Amber identifies Writing, essay subjects, and chapter markers. Copper identifies Labs headings, experiment symbols, and prototype labels. Rose marks the rule on essay opening quotes. Labels and shapes carry the same meaning in print.

## Typography

The site uses the system sans-serif stack. Do not add a display face or article-specific font without changing the site-wide design system.

The hierarchy is intentionally modest:

- body copy is approximately `1rem–1.05rem`, with generous line height;
- article copy uses `1.8` line height;
- article titles scale responsively and use tighter tracking;
- section headings are materially smaller than article titles;
- eyebrows and metadata use small type, muted or accent color, and restrained uppercase tracking.

Use weight and size before introducing boxes, fills, or ornaments.

Avoid excessive typographic emphasis inside prose. Bold, blockquotes, code, and callouts all compete for attention; they should not become the normal appearance of a paragraph.

## Measure and layout

Every essay shares one responsive column system for its opening and chapters.
When the essay container has at least 64rem of readable width, use two equal
columns with a 48px gutter: prose on the left and supporting visuals on the right.
The 1240px essay shell caps each column at 596px. Chapter headings span both
columns. When a chapter has supporting visuals, prose occupies the left column
and visuals the right. Without visuals, prose flows down the left column and
then the right, balanced separately within each chapter. A 1px muted rule in the
gutter separates the two prose columns beneath the heading. Use the site line
color; omit the rule in stacked layouts and between prose and supporting visuals. Tables remain
in the prose flow and do not reserve a supporting visual column. Keep paragraphs,
callouts, lists, code blocks, tables, and figures together where they fit; keep subsection
headings with the following text. Do not add illustrations just to fill space.
Endnotes use the same two balanced columns, 48px gutter, and muted divider across
the full essay width. Each numbered citation stays together, reading down the
left column before the right. The footer retains its left-column alignment.

Below that threshold, and with enlarged text or print, use one centered reading
column capped at 640px. Container queries use rem units so enlarged text triggers
the same reflow. Keep headings before prose and figures after prose in DOM order;
stack opening art and supporting diagrams below their prose at narrow widths.
Opening diagrams reflow into readable labeled nodes on phones; illustrations
retain their aspect ratio. Keep text left-aligned and preserve natural word spacing.
Use one prose column in stacked layouts; never shrink text to fit.

The general site shell is capped at `--max: 1120px`; essays use the shared 1240px
shell. Titles and descriptions span the essay opening above the copy and art.
The same subject symbol from the homepage/archive sits beside each essay title
(40px desktop, 32px phone). Use the shared partial and symbol mapping, with no
per-article copies of the SVG. Keep its decorative semantics and the title's
accessible name. Printed essays omit this decorative symbol.

The homepage opens with a compact introduction and one featured essay on a
charcoal panel against the near-black page. Its title, description, date,
reading time and link sit beside the cover illustration on wide screens and above
it on phones. Place the featured label at the upper left and the stacked date
and reading time at the upper right of the editorial column, allowing the header
to reflow at enlarged text sizes. Keep the full title linked and center the
primary reading action beneath the description, with clear space before the
preview controls on phones. On phones, preserve the title as the dominant
heading, use a compact title and subtitle scale and at least 1rem for summary
copy, and center the preview controls directly above the illustration. Keep
the reading action and view controls visible in the ordinary phone viewport
without reducing their touch targets. On short, narrow phones, the portrait, title
and entire reading action still fit in the first viewport; reduce spacing rather
than text or touch-target sizes. Below the feature, place recent writing
to the left of Labs.
Keep that reading order when the columns stack. Link to the writing archive,
RSS and the experiments from their respective sections. Open source follows Labs
in the same right-hand column on wide screens and in document order on phones.
Work remains a primary navigation destination, not a duplicate homepage section.

The Writing archive leads with the latest essay and links to its opening
chapters when available. Group the remaining essays by publication month in
reverse chronological order. On wide screens, the month sits beside its entries,
with the date and reading time beside each title and description. On phones,
stack the month above its entries and their metadata below the description.

Whitespace should separate ideas before borders or containers do. Prefer vertical rhythm to card proliferation.

## Home identity and site footer

In the compact homepage identity, use the shared decorative location pin beside
Oakland. Keep the identity independent of employer and role. The existing
editorial introduction describes the subjects of the writing; the Work and About
pages provide career context. On phones, retain the compact name and location.

Use small, decorative icons next to the location and every footer link. Preserve
the visible labels and canonical link destinations. Reuse the Headland glyph
and local GitHub mark; use thin current-color line icons for other destinations.
Keep icon and label together with at least a 44px link target and allow the links
to reflow on phones and at enlarged text sizes.

## Article chrome

Every essay uses `layouts/writing/single.html`, `layouts/partials/essay-content.html`, and `assets/css/essays.css`. No article-specific layout or stylesheet.

- The Writing link and calculated reading time appear above the title. The Contents disclosure links to the essay's headings. Show publication dates on the homepage and in the archive.
- The title and description span the full essay width above the opening columns. The accent callout and opening prose sit beside the relevant visual beneath them. The first introductory blockquote becomes the opening callout without duplicating it; RSS keeps the authored order. Use `essay_visual` for a shared vector diagram or `essay_image` for an existing illustration. Large illustrations fade into the background; opening visuals stack below prose on phones. Print omits opening art.
- Every Markdown H2 starts a chapter with a generated two-digit number, short accent rule, common heading size, and thin divider. H3 is an unnumbered subsection.
- Chapters share the responsive columns described above. Headings precede prose; supporting diagrams follow it in DOM order and appear beside it on wide screens. Tables retain their authored position within prose. Heading and spacing treatments stay shared.
- All essays share the same archive/feed footer and citation behavior.

Chapter numbers come from heading order, not handwritten numbers. Do not independently opt articles into a different contents menu, heading treatment, or metadata position.

## Work icons

In section navigation, reuse the full-color project and company artwork at 20px. Keep these icons decorative and preserve the 44px link targets.

Use actual company logos beside company headings and career entries, consistently
fitted inside 36px circular frames with 5px padding and a white interior. Preserve
each logo's proportions and brand colors. Bundle the assets locally; do not use
stock icons, redraw logos, tint them to match the site, or hotlink remote favicons.
Use a company's standalone brand mark when available, and its real wordmark
otherwise. Sources and extraction notes live in `static/logos/companies/README.md`.

Upstream contribution headings use locally bundled GitHub owner or organization
avatars in the same 36px circular badge, with the same 5px padding and 12px gap.
The shared `.work-logo` class keeps both treatments consistent. Keep project names
beside the decorative avatars and align descriptions beneath the names. Avatar
sources live in `static/logos/projects/README.md`.

Featured repositories use their own transparent 64px marks beside a compact
header: title and a small, non-interactive status pill, then a short description.
Keep the icon beside the text; allow the title and status to wrap as needed on
phones and with enlarged text. The heading retains its section anchor and the
logo keeps its image description. Body paragraphs keep the full reading width below
the header. Use site colors for the pill, with written status rather than color
alone. The `featured-project-header-no-overlap` and
`featured-project-description-order` rules protect these relationships.

Speaking engagements use the same badge and alignment, with an official event
icon beside the conference name and the talk details beneath it. Keep the event
assets local and document sources in `static/logos/events/README.md`.

Work uses one combined career narrative from `data/career.yaml`, not separate
descriptions and chronology. Group actual job titles under one employer logo,
with newest roles first and a thin vertical path connecting small role markers.
Place descriptions under the roles they describe; retain company-wide context
at company level rather than assigning it to an unverified role or date range.
Dates belong below each role; employer tenure belongs below the company name.
Keep unknown promotion dates unspecified rather than estimating them.

## Links

Links use the accent color with a thin underline where needed for legibility. Hover may move toward the primary text color.

Do not invent article-specific link colors or animated treatments.

Navigation uses Writing, Labs, Open source, Work, and About in that order.
At 44em and below, stack the existing sage glyphs above readable text labels
in one navigation row at normal text sizes. Above that, keep glyphs inline
with their labels. On narrow interior pages, retain the compact Source label
and the full accessible name Open source. Keep 44px targets and mark the current
destination with a short underline. Allow reflow at enlarged text sizes.
Labs holds experiments with explicit prototype status and limitations. Open source
includes maintained tools, dotfiles, activity, and upstream contributions, separate
from career history. Activity is a dated public GitHub calendar snapshot, not a
measure of impact; show the last 13 weeks on phones and the full year on desktop.

## Citations

Citations are contextual, not ornamental.

The preferred article treatment is the existing subtle underline on the exact phrase or claim related to the source. Do not underline an entire paragraph when a phrase is sufficient. Do not restore large numeric footnote markers as the primary interaction.

Citation interaction may reveal richer source detail, but the prose must remain readable without opening it. The fallback footnotes must remain available for non-interactive and print contexts. Endnotes span the essay width in two balanced columns on wide screens, using the same gutter and muted divider as prose. Narrow layouts, enlarged text, and print use one centered reading column. Keep each source together, including its explanation and return link.

Citation styling must not make sourced prose visually louder than the argument itself.

## Blockquotes and callouts

Use the Socrates treatment everywhere: a four-pixel accent rule, the common dark surface, shared padding, and normal system sans-serif text. No serif or italic article theme.

Ordinary Markdown blockquotes use this treatment. Use them for a quotation or a central question or proposition worth returning to. Each developed essay should have a clear visual pause, usually in its opening or at a consequential decision. Do not manufacture a maxim or repeat prose just to fill a box.

An optional `callout` front-matter field supports the opening treatment. Prefer a blockquote in the body when the passage belongs in the argument and full-text RSS.

## Interface screenshots

Place wide interface captures below the chapter prose so they can span both columns. For dense terminal screens, supply a `mobile` image to the `ui-capture` shortcode. Frame the action described by the caption so the reader can see it at phone width without panning. Link to the full desktop capture for surrounding context.

## Diagrams

Diagrams exist to carry information that prose communicates less efficiently: loops, dependencies, sequences, comparisons, state changes, and layered structures.

All diagrams should:

- use the common palette and typography;
- fit within the available width at every supported viewport;
- avoid tiny labels that require zooming;
- preserve alignment and hierarchy when text wraps;
- use borders, arrows, spacing, and accent bars consistently;
- include an accessible label or equivalent textual explanation;
- avoid decorative complexity that does not encode information.

Use the Midnight canvas for shared live diagram panels and the raised surface for nodes in HTML and SVG. Use sage for ordinary flow, blue for verification and evidence, amber for constraints and unverified output, copper for items that need attention, and rose for a broken guarantee. Pair each color with visible text or a distinct shape or line pattern that communicates the same meaning in grayscale and print. Illustrations, screenshots, brand marks, and data visualizations retain their own colors.

The Studio cover depicts the six components in one repository as exploded work
surfaces, with Headland accent colors and distinct motifs: Indie (decisions),
Copydesk (editing), Producer (execution), Stagehand (isolated checkouts),
OneSheet (change evidence), and Publisher (delivery). The layers are an inventory,
not a dependency stack. Keep component labels in responsive HTML, use official
marks when available, and reflow instead of clipping labels at enlarged text.
The cover and essay opening use the same six-component illustration, marks and
primary-title/subtitle hierarchy. The featured title remains a single semantic
heading; the essay preserves the shared opening columns, article metadata and
chapter layout. The working-loop diagram inside the essay depicts actual handoffs
and GitHub as external. In print, companion card descriptions stay on a
separate line below their titles so the two do not run together.

Prefer CSS/HTML diagrams when they need to reflow with content. Prefer static images only when the visual cannot reasonably be represented responsively in the site system.

Diagram text should meet 4.5:1 contrast against its rendered background, or 3:1 for WCAG large text. Essential borders, arrows, and connectors should meet 3:1 against the colors they touch. Check the rendered result when opacity or overlapping paint changes the contrast. Quiet dividers can be lower contrast when readers can understand the diagram without them.

### Diagram emphasis

Give the reader one clear place to look for the diagram's main point. Use the semantic outline for secondary cues and add ink to the key label when it needs more emphasis. In a sequence that leads to evidence, set the evidence step's label in blue as well as its outline. Check the result at 390 CSS pixels and in grayscale. Labels, arrowheads, and grouping should communicate the same relationship in both views.

### Shared diagram components

Review the diagram partials in the essays where they appear. Compare node roles and sequence layouts at phone and desktop widths.

The shared Sage tokens and web surfaces supply color values. The semantic tokens in `assets/css/diagrams.css` give those values jobs such as canvas, node fill, ordinary flow, evidence, caution, attention, and mismatch. Diagram styles consume those roles. Viewrule checks the rendered result for the current palette.

- **Atoms** in `layouts/partials/diagrams/atoms/` render a single labeled node or direction arrow. A node accepts a label, optional detail, and role. Roles are `neutral` (the default), `accent` for ordinary emphasis, `evidence`, `caution`, `attention`, and `mismatch`. Workflow roles include `input` for source material, `delivery` for a handoff, `decision` for a choice, `repeat` for recurring activity, and `skill` for a reusable procedure. Each node pairs its title with a role symbol. Keep symbols in neutral ink on a quiet surface. Use off-white titles on sage-outlined cards. Amber, blue, copper, and rose can also color the title. Use the neutral node when a step needs no emphasis. Give comparable cards within a figure the same structure. When the figure uses numbers or custom icons to explain its structure, apply those cues to every comparable card. Use a right or down arrow when adjacent text and diagram structure already convey the direction.
- **Patterns** in `layouts/partials/diagrams/patterns/` compose atoms into a readable structure. The sequence takes a diagram ID, a page-unique caption ID, a panel label and description, a figure number and caption, and ordered steps. Each step supplies node fields and a note. On screen, use a sentence-case figure heading and muted subtitle. Within each card, lead with the role-colored title, then the description and a quieter note below a fine divider. Keep the figure caption at the same visual level as the notes.
- **Essay shortcodes** supply wording, order, and semantic roles. A branching diagram can compose the same atoms with its own accessible structure.

Essay figures share sentence-case headings and quiet captions. Preserve the structure that explains each relationship, including loops, numbered stacks, and parallel paths. Use the same node atoms when roles and symbols help distinguish the steps.

Add an atom when the same element recurs across diagrams. Add a pattern when several figures share the same structure and responsive behavior.

## Accent bars and rules

The accent color can mark hierarchy or direction, especially in diagrams and designed essays. Use it sparingly.

Thin `--line` rules are the default separator between structural regions. Accent rules indicate emphasis or semantic relationship; they should not replace ordinary separators everywhere.

Repeated accent bars should share width, thickness, spacing, and alignment within a composition.

## Images and portraits

Portraits are circular throughout the site. Preserve the source image's aspect ratio and use `object-fit: cover` for circular framing.

Do not allow important facial content to be clipped by a responsive crop. Verify portrait composition at desktop and phone widths.

Article images should preserve intrinsic aspect ratio, stay within their container, and include captions when context is not obvious from the surrounding prose.

## Code and tables

Keep code identifiers and file paths whole in tables; use horizontal scrolling
when required instead of splitting their spelling across lines.

Rust blocks use one shared syntax palette across the site. Types are blue, enum
constructors violet, functions gold, parameter declarations peach, fields mint,
and keywords rose. Punctuation stays quieter than names. Use the Rust grammar's
syntax categories rather than manually coloring individual words in articles.
These categories follow syntax and naming conventions, not compiler name resolution.
The palette in `data/syntax/palette.json` uses the normal code surface and keeps
token contrast at least 4.5:1. Highlighting remains static and copyable, including
in RSS; print uses black text with bold keywords. Code retains the shared font,
reading columns, and horizontal scrolling. Do not add per-article code themes.

When a Rust block is an excerpt from a reference project, give its fence a
`filename` attribute. The shared caption shows the path and an Excerpt label;
the page's optional `code_source` URL links it to the complete source at a pinned
revision. Keep captions outside the copyable code and attached to their block
in responsive columns and print.

Inline code uses the shared dark surface and compact padding. Code blocks use the same surface with a thin site rule and horizontal scrolling when required.

Chapter tables retain their authored position beside the text and subsection heading
that introduce them. A table alone does not count as a supporting visual: without a
diagram, the chapter still flows through both balanced prose columns on wide screens.
Keep each table together where it fits, with a local horizontal scroll container for
narrow screens. Preserve the same content order in the page and full-text RSS. Do not
shrink table text until it becomes unreadable merely to avoid scrolling.

Fenced code uses Headland syntax colors through shared Chroma classes in `assets/css/editorial.css`. In print, code inherits the document ink color.

## Responsive behavior

The primary verification widths are desktop, tablet, ordinary phone, and narrow phone. The existing CSS uses breakpoints around 1000px, 700px, 600/560px, and 360px; new components should work with that responsive model rather than accumulating arbitrary nearby breakpoints.

At every supported width:

- no horizontal page overflow;
- no clipped text or controls;
- no overlapping labels, diagrams, or navigation;
- minimum interactive targets remain approximately 44px;
- reading order remains sensible when columns collapse;
- diagrams remain understandable without pinch zoom;
- headings wrap naturally;
- long URLs and code cannot force the page wider;
- the first mobile viewport should have an intentional hierarchy rather than a cropped desktop composition.

Prefer reflow over scale-down.

## Interaction and accessibility

Keyboard focus uses the shared accent outline and must remain visible.

Interactive behavior must not depend on hover alone. Citation popovers, disclosure elements, navigation, and any future controls need keyboard and touch behavior.

Color cannot be the only indicator of state. Current navigation uses an underline; citation relationships use underline changes in addition to color.

Respect semantic HTML before adding ARIA. Motion should be unnecessary to understand the interface.

## One format across essays

Socrates supplies the chapter and diagram composition; the rest of the site supplies the font and palette. Socrates itself follows the same template as every other essay.

Allowed differences are content-driven: chapter count, diagram topology, an existing relevant illustration, and the length of the argument. Font, heading size, numbering, callout treatment, spacing, and article chrome are shared.

A new diagram may need its own geometry, but it must use the shared panel, node, label, caption, and responsive conventions. Improve the shared components instead of introducing page-specific CSS.

## Avoid visual drift

Watch for these failure modes across the corpus:

- slightly different greens introduced by individual components;
- arbitrary border radii;
- several versions of the same callout;
- inconsistent article widths;
- headings with different spacing for no semantic reason;
- one-off mobile breakpoints fixing symptoms rather than layout;
- diagrams with unrelated arrow, label, or border conventions;
- dates or metadata competing with titles;
- citation treatments changing between articles;
- decorative cards accumulating because an article feels visually sparse.

The answer to visual monotony is better composition, not more component types.

## Implementation rules

1. Reuse CSS custom properties from the shared system.
2. Prefer shared classes and semantic components to page-specific selectors.
3. Keep essay layout in the shared stylesheet. Content-specific diagram geometry may vary, but must reuse the shared visual conventions.
4. Do not solve overflow with `overflow: hidden` on a parent when content should reflow.
5. Do not use fixed heights for text-bearing components unless the content is strictly bounded.
6. Avoid absolute positioning for relationships that need to survive text wrapping.
7. Test real content, not placeholder strings.
8. Preserve print fallbacks for reading content and citations.
9. Keep JavaScript progressive: the underlying content must remain usable if enhancement fails.
10. Treat visual verification as part of implementation, not a final polish pass.

## Enforcing the essay standard

[Viewrule](https://github.com/lanej/viewrule) owns the essay detector. The executable
contract is `.ui-review/rules.json`; `.ui-review/site.json` declares capture settings.
The shared CSS implements the layout independently. Expected geometry never comes
from the stylesheet being checked.

| Standard | Viewrule rule |
| --- | --- |
| The portrait fits beside the identity, and the feature title and reading link are in the first desktop viewport | `home-portrait-and-identity-no-overlap`, `home-feature-visible` |
| Feature metadata sits above the title, aligned right without overlapping the label; the reading action is centered below the summary | `home-feature-header-no-overlap`, `home-feature-meta-right`, `home-feature-copy-order`, `home-feature-action-centered` |
| On short, narrow phones the portrait, title and reading action fit in the first viewport; on ordinary phones the reading action and preview controls fit; the controls remain centered above the preview, at least 44px tall, and reflow at enlarged text sizes | `home-feature-small-reading-action-visible`, `home-feature-mobile-controls-visible`, `home-preview-mobile-centered`, `home-preview-mobile-order`, `home-feature-controls-target-size`, `home-feature-mobile-summary-size` |
| Writing and Labs align below the feature on wide screens and stack in that order on phones, with Work below both | `home-destination-first-row`, `home-destination-left-edge`, `home-destination-right-edge`, `home-destinations-no-overlap`, `home-destinations-phone-order`, `home-work-follows-destinations` |
| Archive heading, lead essay and month groups align to the site shell | `writing-index-shell-alignment`, `archive-right-edge` |
| The lead precedes the monthly archive, each title precedes its summary and month headings sit above entries on phones | `archive-chronology-order`, `archive-entries-no-overlap`, `archive-entry-order`, `archive-phone-month-order` |
| Subject symbols fit beside their titles and stay within 32px at default text size | `discovery-visual-title-no-overlap`, `discovery-symbol-height` |
| Fill the centered 640px column when stacked; align all wide-screen prose columns | `essay-reading-measure`, `essay-reading-measure-print-enlarged`, `essay-wide-prose-left`, `essay-wide-prose-right`, `essay-wide-support-right`, `essay-wide-columns`, `essay-prose-local-measure` |
| Heading before prose; supporting visuals alongside on wide screens and after prose when stacked | `essay-chapter-order`, `essay-support-order-narrow`, `essay-support-order-print-enlarged`, `essay-support-columns-no-overlap` |
| Every authored chapter and visual container remains visible | `essay-chapters-visible`, `essay-visuals-visible` (`vertical-order`) |
| Opening visuals follow prose when stacked and stay separate on wide screens; title icons remain visible | `essay-opening-order-narrow`, `essay-opening-order-enlarged`, `essay-opening-no-overlap`, `essay-title-icon-present` |
| Top-to-bottom paragraphs in single-column states; native column flow in wide text-only chapters | `essay-paragraph-order` (`vertical-order`) |
| Left-aligned prose; two balanced columns for wide text-only chapters, one otherwise | `essay-prose-alignment`, `essay-prose-direction`, `essay-prose-columns`, `essay-text-only-columns-wide`, `essay-prose-columns-narrow`, `essay-prose-columns-print-enlarged` (`style`) |
| Full-width chapter headings and text-only containers | `essay-chapter-title-span` (`align`) |
| Shared gutter, balanced columns, intact blocks where possible | `essay-text-only-column-gap`, `essay-text-only-column-balance`, `essay-text-only-column-rule`, `essay-text-only-keep-blocks` (`style`) |
| Text components do not truncate their own content | `site-text-not-clipped` (`no-clip`) |
| Visible captions on shared diagrams | `site-diagram-context` (`context`) |
| Midnight panels and raised nodes in shared HTML and SVG diagrams | `midnight-diagram-panel-color`, `midnight-diagram-node-color` (`style`), `midnight-opening-diagram-svg-fill` |
| Semantic outlines use the approved palette | `midnight-diagram-evidence-outline`, `midnight-diagram-caution-outline`, `midnight-diagram-attention-outline`, `midnight-diagram-mismatch-outline`, `midnight-opening-diagram-evidence-stroke` |
| The evidence step in a sequence uses blue label ink on screen | `sequence-evidence-label-ink` (`style`) |
| Blue evidence ink and connector on screen, with visible label and direction in print | `feedback-return-ink`, `feedback-return-line` (`style`), `feedback-return-context` (`context`) |
| At least 16px desktop home introduction text, omitted on phones | `site-introduction-text` (`min-font-size`), `home-desktop-introduction-visible` (`visible-count`); shared header browser checks verify mobile omission |
| Page overflow and confirmed WCAG A/AA accessibility violations, including text contrast | Built-in Viewrule checks |

The English essay corpus uses left-to-right text. The direction rule makes CSS
`text-align: start` equivalent to physical left alignment; right, center, and
justified prose fail. Print uses dark text on light surfaces through the shared
print tokens, including code, tables, and diagram labels.

Every selected essay runs at 320, 390, 768, 961, 1100, 1440, and 3840 CSS pixels.
Every essay also runs at 1440px in print media and at 200% root text. When selected, the homepage and Writing archive run at all seven widths, plus 200%
root text at 320, 390, and 1440px. Other pages run at mobile, desktop, and 4K widths (404 at
mobile and desktop). Change builds select affected routes; scheduled/manual audits
cover all pages. Selection never removes states from an affected route. Full-page captures include overlapping native-scale details;
incomplete coverage fails rather than passing a resized overview.

Essay selectors are optional on non-essay pages. Each essay's required readiness
selector includes `.sc-article .sc-section`, and required chapter order groups
ensure prose and headings cannot silently disappear. Supporting visuals remain
optional in text-only chapters, which retain the shared prose alignment. Full-text RSS, chapter numbering, citation behavior,
and other functional checks remain in the website workflow.

Run the commands in [Viewrule integration](docs/viewrule.md). The previous Python
chapter detector and its regression were removed; the installed Viewrule workflow
now owns their readable, broken, and document/CSS mismatch cases. Extend that
engine when a new measurement is needed rather than adding a local detector.

An intended change to the measure updates the relevant rule, this explanation,
and the shared CSS together, with current previews for review. A passing geometry
check does not establish comfortable line length for every platform font or prove
that a diagram supports an argument. Contrast cases axe cannot resolve remain
explicit manual-review items.

## Visual review

Before publishing or changing a shared component:

1. Render the affected page at desktop and phone widths.
2. Check the first viewport independently; it establishes the page hierarchy.
3. Scan the full page for horizontal overflow, clipping, alignment drift, and accidental density changes.
4. Check headings with wrapping and long links.
5. Inspect every diagram at the narrowest supported width.
6. Verify keyboard focus and touch targets.
7. Exercise citation and disclosure interactions.
8. Compare the page beside Socrates and one other essay. Typography and chapter treatments must match.
9. Ask whether any new visual treatment encodes meaning or merely adds novelty.
10. If a one-off fix appears likely to recur, move the rule into the common system before publishing.

## Corpus-level review

Periodically inspect several pages together rather than reviewing each in isolation.

The site should exhibit stable answers to these questions:

- What color means emphasis?
- What does a link look like?
- How wide is readable prose?
- How are sections separated?
- How are sources indicated?
- How does a diagram label hierarchy?
- What happens when a layout reaches phone width?
- Which treatments are semantic, and which are merely compositional?

If two pages answer one of these differently without a content-driven reason, that is drift.

## Relationship to `WRITING.md`

`WRITING.md` lets the argument determine the number and substance of the chapters. It does not authorize different visual formats.

The combined rule is:

> **One reading format. Different arguments.**

Readers should recognize the site before they recognize the template.

## Discovery item visuals

Pair each recent essay title with its subject symbol and description. Keep dates
and reading times together in smaller, muted type. The Labs preview uses the
experiment's own image and identifies it as a prototype.

Use shared, label-free symbols with consistent line weight and the site accent.
At this small size, judgment and inquiry symbols identify the Damocles and Socrates
essays; their existing illustrations remain in the article openings. Labs symbols
represent the route experiment and layout demonstration, not invented project logos.
Adjacent titles supply accessible context; symbols are decorative. New essays
fall back to a document symbol.

The homepage portrait sits to the left of the name, role and location. The
descriptive introduction sits alongside them above 44em and is omitted visually
on phones so the featured essay follows the identity directly. Keep the portrait
first in the source order and retain the description in the document source.
