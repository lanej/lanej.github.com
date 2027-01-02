"""Small browser smoke suite for layout behavior that static checks cannot cover."""
import argparse
import json
from pathlib import Path
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright
from header_checks import verify_header
from polish_checks import verify_glyphs


ROUTES = (
    ('/', 'home'), ('/writing/', 'writing'), ('/labs/', 'labs'), ('/headland/', 'headland'), ('/headland/code/', 'headland-code'), ('/open-source/', 'open-source'), ('/record/', 'work'), ('/about/', 'about'),
) + tuple(
    (f'/writing/{path.parent.name}/', path.parent.name)
    for path in sorted(Path('public/writing').glob('*/index.html'))
)
VIEWPORTS = ((320, 480), (390, 664), (768, 900), (961, 900), (1100, 900), (1440, 900))


def verify_sage_palette(page):
    families = json.loads(Path('data/sage.json').read_text())['families']
    swatches = [color for family in families for color in family['swatches']]
    headings = page.locator('.color-theme-section h2 a')
    assert [title.strip() for title in headings.all_text_contents()] == [family['name'] for family in families]
    marks = headings.evaluate_all("""(headings, paths) => headings.map((heading, index) => {
        const actual = heading.querySelector('svg path');
        const expected = document.createElementNS('http://www.w3.org/2000/svg', 'path');
        expected.setAttribute('d', paths[index]);
        return [Math.abs(actual.getTotalLength() - expected.getTotalLength()),
                getComputedStyle(heading).color];
    })""", [family["mark"]["path"] for family in families])
    # Hugo minifies path commands, so compare geometry rather than source strings.
    for family, mark in zip(families, marks):
        rgb = tuple(bytes.fromhex(family["mark"]["ink"][1:]))
        assert mark[0] < 0.01 and mark[1] == f"rgb{rgb}", mark
    # The website reads the canonical stylesheet's role and named-color
    # variables through its own reading-specific aliases.
    styles = page.evaluate("""() => {
        const css = getComputedStyle(document.documentElement);
        return ['--text', '--sage-color-snow', '--sage-role-syntax-constant', '--syntax-constant']
            .map(key => css.getPropertyValue(key).trim().toLowerCase());
    }""")
    assert styles[0] == styles[1] and styles[2] == styles[3], styles
    links = page.locator('.color-theme-color')
    assert links.count() == len(swatches) == 37
    actual = links.evaluate_all("""links => links.map(link => [
        link.querySelector('strong').textContent,
        link.querySelector('code').textContent,
        new URL(link.href).searchParams.get('q'),
        getComputedStyle(link.querySelector('.color-theme-swatch')).backgroundColor
    ])""")
    for color, row in zip(swatches, actual):
        value = color['hex']
        rgb = tuple(bytes.fromhex(value[1:]))
        assert row == [color['name'], value, value, f'rgb{rgb}'], row

    palette = {color['name']: f"rgb{tuple(bytes.fromhex(color['hex'][1:]))}" for color in swatches}
    images = page.locator('.color-theme-header img')
    assert images.count() == 2
    images.evaluate_all("items => Promise.all(items.map(image => image.decode()))")
    key = page.locator('.sage-key a').evaluate_all("""links => links.map(link => [
        link.innerText.trim(),
        document.querySelector(link.hash)?.querySelector('h2')?.innerText.trim(),
        link.getBoundingClientRect().height,
        [...link.querySelectorAll('.sage-band span')].map(swatch =>
            swatch.getBoundingClientRect().width > 0 && getComputedStyle(swatch).backgroundColor)
    ])""")
    for family, (label, target, height, colors) in zip(families, key, strict=True):
        assert label == target == family['name'] and height >= 44, (label, target, height)
        assert colors == [palette[color['name']] for color in family['swatches']], colors

    # Each shade specimen must render the released foreground role.
    pairs = [
        ('Teal', 'Absence', 'Deep Teal', 'Number', [
            ('null', 'syntax.null', 'Teal'), ('42', 'syntax.number', 'Deep Teal'),
        ]),
        ('Green', 'Local call', 'Deep Green', 'Imported call', [
            ('normalize', 'syntax.function', 'Green'), ('pricing', 'syntax.module', 'Slate'),
            ('quote', 'syntax.function.imported', 'Deep Green'),
        ]),
        ('Cyan', 'Field', 'Cool Violet', 'Constant', [
            ('limit', 'syntax.member', 'Cyan'), ('MAX_TOTAL', 'syntax.constant', 'Cool Violet'),
        ]),
        ('Periwinkle', 'Type', 'Deep Periwinkle', 'Primitive', [
            ('Result', 'syntax.type', 'Periwinkle'), ('bool', 'syntax.primitive', 'Deep Periwinkle'),
        ]),
    ]
    specimens = page.locator('.sage-shade-pair')
    assert specimens.count() == len(pairs)
    for specimen, (base, base_label, deep, deep_label, roles) in zip(specimens.all(), pairs):
        assert specimen.evaluate('(el) => getComputedStyle(el).backgroundColor') == palette['Midnight']
        legends = specimen.locator('.sage-shade-label').evaluate_all("""items => items.map(el => [
            el.querySelector('strong').textContent,
            el.querySelector('small').textContent,
            getComputedStyle(el.querySelector('strong')).color,
            getComputedStyle(el).borderTopColor
        ])""")
        assert legends == [
            [base, base_label, palette[base], palette[base]],
            [deep, deep_label, palette[deep], palette[deep]],
        ], legends
        tokens = specimen.locator('[data-shade-role]').evaluate_all("""items => items.map(el => [
            el.textContent, el.dataset.shadeRole, getComputedStyle(el).color
        ])""")
        assert tokens == [[token, role, palette[name]] for token, role, name in roles], tokens


def verify_studio_plate(container):
    title = [container.locator(f'.cover-{part}').inner_text().strip()
             for part in ('main-title', 'subtitle')]
    labels = container.locator('.plate-legend > span')
    assert labels.all_text_contents() and [name.strip() for name in labels.all_text_contents()] == [
        'Indie', 'Copydesk', 'Producer', 'Stagehand', 'OneSheet', 'Publisher'
    ]
    plate = container.locator('.studio-cover-art')
    assert plate.is_visible()
    plate.evaluate('(img) => img.decode()')
    for component, asset in zip(labels.all(), ['indie', 'copydesk', 'producer', 'stagehand', None, 'publisher'], strict=True):
        assert component.is_visible()
        assert component.locator(f'image[href$="/logos/projects/{asset}.svg"]' if asset else 'svg path').is_visible()
    return title, plate.get_attribute('src'), plate.get_attribute('alt')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--url', default='http://127.0.0.1:8765/')
    parser.add_argument('--output', default='artifacts/smoke')
    parser.add_argument('--chromium-path', default='')
    parser.add_argument('--selection', help='Page selection JSON generated by viewrule.py select.')
    args = parser.parse_args()
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    checks = []
    routes = ROUTES
    if args.selection:
        selected = set(json.loads(Path(args.selection).read_text())['routes'])
        routes = tuple((route, label) for route, label in ROUTES if route in selected)

    if not routes:
        report = {'status': 'passed', 'checks': [], 'reason': 'No affected browser routes'}
        (out / 'report.json').write_text(json.dumps(report, indent=2))
        print(json.dumps({'status': 'skipped', 'browser_checks': 0}))
        return

    with sync_playwright() as pw:
        launch = {'executable_path': args.chromium_path, 'args': ['--no-sandbox']} if args.chromium_path else {}
        browser = pw.chromium.launch(**launch)
        essay_icons = {}
        if any(route.startswith('/writing/') and route != '/writing/' for route, _ in routes):
            archive = browser.new_page()
            archive.goto(urljoin(args.url, '/writing/'), wait_until='networkidle')
            essay_icons = dict(archive.locator('.reading-lead, .reading-entry').evaluate_all(
                '(items) => items.map(item => [item.querySelector("h2 a, h3 a").getAttribute("href"), item.querySelector(".item-visual svg").outerHTML])'
            ))
            archive.close()
        for width, height in VIEWPORTS:
            context = browser.new_context(
                viewport={'width': width, 'height': height},
                has_touch=width <= 700,
                is_mobile=width <= 700,
                color_scheme='dark',
            )
            page = context.new_page()
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))

            cover_signature = None
            for route, label in routes:
                entry = ({320: '/sage-midnight/', 390: '/design-system/'}.get(width, route)
                         if route == '/headland/' else route)
                response = page.goto(urljoin(args.url, entry), wait_until='networkidle')
                if entry != route:
                    page.wait_for_url(urljoin(args.url, route))
                assert response and response.ok, f'{route}: navigation failed'
                assert page.locator('h1').count() == 1, f'{route}: expected one h1'
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'{route}: horizontal overflow at {width}px'
                assert not errors, f'{route}: browser errors: {errors}'

                verify_header(page, width)
                verify_glyphs(page, route)
                page.evaluate('document.activeElement?.blur()')
                page.keyboard.press('Tab')
                assert page.locator('.skip-link').evaluate('(a) => a === document.activeElement'), f'{route}: skip link not first focus target'

                page.locator('.skip-link').evaluate('(a) => a.blur()')
                nav_heights = page.locator('.site-header nav a').evaluate_all(
                    '(items) => items.map(a => a.getBoundingClientRect().height)'
                )
                assert all(height >= 44 for height in nav_heights), f'{route}: small navigation target'

                if route == '/':
                    assert page.locator('.cover-shelves section').evaluate_all(
                        '(items) => items.map(el => el.id)'
                    ) == ['writing', 'labs', 'open-source'], 'Writing must lead Labs and Open source'
                    assert page.locator('.cover-entry').count() >= 1, 'Homepage writing missing'
                    assert page.locator('.cover-labs .lab-label').inner_text().startswith('Interactive')
                    assert page.locator('.cover-labs h3 a').get_attribute('href').startswith('/labs/#')
                    assert page.locator('.cover-labs a[href="/labs/"]').count() == 1
                    feature = page.locator('.cover-story')
                    if feature.count():
                        workflow = feature.get_by_role('radio', name='Components')
                        terminal = feature.get_by_role('radio', name='Terminal')
                        assert workflow.is_checked() and feature.locator('.studio-cover-art').is_visible()
                        cover_signature = verify_studio_plate(feature)
                        assert cover_signature[0] == ['Studio', 'A Workshop for Coding Agents']
                        title = feature.get_by_role('link', name='Studio: A Workshop for Coding Agents')
                        action = feature.get_by_role('link', name='Read the essay')
                        assert title.is_visible() and action.is_visible()
                        assert feature.locator('.cover-meta time').is_visible()
                        assert 'min read' in feature.locator('.cover-meta').inner_text()
                        for link in (title, action):
                            assert link.get_attribute('href') == '/writing/studio/'
                            if width <= 700:
                                link.tap()
                            else:
                                link.click()
                            page.wait_for_url(urljoin(args.url, '/writing/studio/'))
                            page.go_back(wait_until='networkidle')
                        title.focus()
                        page.keyboard.press('Enter')
                        page.wait_for_url(urljoin(args.url, '/writing/studio/'))
                        page.go_back(wait_until='networkidle')
                        page.evaluate('window.scrollTo(0, 0)')
                        workflow.focus()
                        page.keyboard.press('ArrowRight')
                        assert terminal.is_checked() and feature.locator('.plate-terminal img').is_visible()
                        feature.locator('.plate-terminal img').evaluate('(img) => img.decode()')
                        page.keyboard.press('ArrowLeft')
                        assert workflow.is_checked() and not feature.locator('.plate-terminal').is_visible()
                    for item in page.locator('.cover-entry').all():
                        assert item.locator('.item-visual svg').count() == 1
                        assert item.locator('time').is_visible()
                elif route == '/headland/code/':
                    def ink(selector):
                        return page.locator(selector).first.evaluate('(node) => getComputedStyle(node).color')

                    assert page.locator('.lab-table tbody tr').count() == len(json.loads(Path('data/sage_review.json').read_text())['rows'])
                    assert ink('[data-ink="boolean.true"]') == ink('[data-ink="variant"]')
                    for role, swatch in [('member', 'cyan'), ('constant', 'cool-violet'),
                                         ('function', 'green'), ('function.imported', 'deep-green'),
                                         ('comment', 'flint')]:
                        value = page.evaluate('(name) => getComputedStyle(document.documentElement).getPropertyValue("--sage-color-" + name).trim()', swatch)
                        assert ink(f'[data-ink="{role}"]') == f'rgb{tuple(bytes.fromhex(value[1:]))}', role
                    assert page.locator('.syntax-lab input').count() == 0
                    assert page.locator('.lab-table thead th').count() == 3
                    assert page.locator('.lab-pass').count() == page.locator('.lab-table tbody tr').count()
                    assert page.locator('.lab-table').evaluate('(e) => e.scrollWidth <= e.clientWidth + 1')
                elif route == '/headland/':
                    assert page.locator('h1').inner_text() == 'Headland'
                    verify_sage_palette(page)
                    assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://lanej.io/headland/'
                elif route == '/writing/':
                    entries = page.locator('.reading-lead, .reading-entry')
                    assert entries.count() >= 1, 'Writing archive is empty'
                    for entry in entries.all():
                        assert entry.locator('.item-visual svg').count() == 1
                        assert entry.locator('time').is_visible()
                        assert 'min read' in entry.locator('.reading-meta').inner_text()
                elif route.startswith('/writing/'):
                    assert not page.locator('.article-header time, .sc-meta time').count(), f'{route}: article exposes publication dates'
                    meta_text = ' '.join(page.locator('.article-meta, .sc-meta').all_text_contents())
                    assert 'min read' in meta_text, f'{route}: article missing reading time'
                    assert page.locator('.sc-section-no').all_text_contents() == [
                        f'{n:02}' for n in range(1, page.locator('.sc-section').count() + 1)
                    ], f'{route}: chapter numbering drift'
                    fonts = page.locator('h1, .sc-deck, .sc-section h2, .sc-section-copy > p').evaluate_all(
                        '(items) => items.map(el => getComputedStyle(el).fontFamily)'
                    )
                    site_font = page.locator('body').evaluate('(el) => getComputedStyle(el).fontFamily')
                    assert fonts and all(font == site_font for font in fonts), f'{route}: essay font differs from site'
                    assert page.locator('.sc-section-visuals [data-essay-diagram]').count() == page.locator('[data-essay-diagram]').count(), f'{route}: misplaced diagram'
                    assert page.locator('.sc-section-copy .essay-table table').count() == page.locator('.sc-section table').count(), f'{route}: table moved away from its prose'
                    for chapter in page.locator('.sc-section').filter(has=page.locator('table')).all():
                        if not chapter.locator('[data-essay-diagram]').count():
                            assert 'sc-section-text-only' in chapter.get_attribute('class'), f'{route}: table reserves an empty visual column'

                    icon = page.locator('.sc-title .item-visual svg')
                    assert icon.count() == 1, f'{route}: missing essay subject icon'
                    if route in essay_icons:
                        assert icon.evaluate('(svg) => svg.outerHTML') == essay_icons[route], f'{route}: essay icon differs from archive'
                    assert page.locator('.sc-hero-art').count() == 1, f'{route}: missing opening visual'
                    assert page.locator('.sc-hero-copy > .sc-accent').count() == 1, f'{route}: missing opening callout'
                    if label == 'studio':
                        essay_signature = verify_studio_plate(page.locator('.sc-hero'))
                        assert essay_signature[0] == ['Studio', 'A Workshop for Coding Agents']
                        if cover_signature:
                            assert essay_signature == cover_signature, 'Studio essay must reuse the featured title and illustration'
                        loop = page.locator('[data-essay-diagram="studio-system"]')
                        assert loop.locator('#studio-system-title image[href$="/logos/projects/studio.svg"]').is_visible()
                        for selector, expected in (
                            ('.studio-system-core strong', [('Indie', 'indie'), ('Producer', 'producer'), ('Publisher', 'publisher')]),
                            ('.studio-system-companion-card strong', [('Copydesk', 'copydesk'), ('Stagehand', 'stagehand'), ('OneSheet', None), ('GitHub', 'github')]),
                        ):
                            titles = loop.locator(selector)
                            assert [name.strip() for name in titles.all_text_contents()] == [name for name, _ in expected]
                            for title, (_, asset) in zip(titles.all(), expected, strict=True):
                                marker = title.locator('.flow-node-role-marker')
                                assert marker.count() == 1 and not marker.text_content().strip(), f'{asset}: generic fallback marker'
                                if asset is None:
                                    assert marker.locator('svg path').is_visible(), 'Missing evidence symbol'
                                    continue
                                image = marker.locator(f'image[href$="/logos/projects/{asset}.svg"]')
                                assert image.is_visible(), f'{asset}: missing brand mark'
                                image.evaluate('''element => {
                                    const asset = new Image()
                                    asset.src = element.getAttribute('href')
                                    return asset.decode()
                                }''')
                        assert 'owning Indie conversation' in loop.locator('figcaption').inner_text()
                    if label == 'studio' and width in (390, 1440):
                        stamp = 'image[href$="/logos/projects/publisher.svg"]'
                        assert page.locator('#publisher-review-has-a-return-address').locator(stamp).count() == 1
                        assert page.locator('.sc-hero-plate .plate-legend').locator(stamp).count() == 1
                        assert page.locator('.studio-system-core.diagram-delivery').locator(stamp).count() == 1
                        nib = 'image[href$="/logos/projects/copydesk.svg"]'
                        editor_chapter = page.locator('#neovim-stays-where-editing-happens')
                        assert editor_chapter.inner_text().strip() == 'Copydesk keeps editing in Neovim'
                        assert editor_chapter.locator(nib).is_visible()
                        for name, asset in [('Copydesk', 'copydesk'), ('Stagehand', 'stagehand')]:
                            selector = f'image[href$="/logos/projects/{asset}.svg"]'
                            companion = page.locator('.studio-system-companion-card strong').filter(has_text=name)
                            assert companion.locator(selector).is_visible()
                            assert page.locator('.studio-system-core').locator(selector).count() == 0
                        for mark in page.locator('.studio-system-stages .studio-role-mark').all():
                            assert mark.evaluate('''svg => {
                                const icon = svg.getBoundingClientRect()
                                const title = svg.closest('strong').getBoundingClientRect()
                                return icon.width >= 16 && icon.width <= 24 && icon.top >= title.top - 1 && icon.bottom <= title.bottom + 1
                            }'''), 'Role marks must fit inside their stage titles'
                        images = page.locator('.sc-ui-capture img')
                        assert images.count() == 5, 'Studio needs all five interface captures'
                        for image in images.all():
                            image.scroll_into_view_if_needed()
                            image.evaluate('(img) => img.decode()')
                            displayed, desktop = image.evaluate("""img => [
                                img.currentSrc, img.closest('figure').querySelector('figcaption a').href
                            ]""")
                            assert (displayed == desktop) == (width == 1440), f'{width}px: wrong capture {displayed}'
                    if label == 'close-the-loop':
                        assert page.locator('.sc-section-copy table').count() >= 1, 'Missing inline table'
                        page.locator('.sc-section').filter(has=page.locator('table')).first.screenshot(path=str(out / f'chapter-table-{width}.png'))
                        page.locator('.sc-section-text-only').first.screenshot(path=str(out / f'chapter-reading-column-{width}.png'))
                    if label == 'socrates':
                        handoff = page.locator('#preserve-intent')
                        assert handoff.locator('[data-essay-diagram]').count() == 2, 'Handoff needs two diagrams'
                        handoff.screenshot(path=str(out / f'chapter-handoff-{width}.png'))
                    page.locator('.sc-hero').screenshot(path=str(out / f'{label}-intro-{width}.png'))

                    for index, panel in enumerate(page.locator('[data-essay-diagram]').all()):
                        cues = panel.locator('.flow-node').evaluate_all('''cards => cards.map(card =>
                            card.querySelector('.flow-node-role-marker,.decision-stage-icon,.sc-layer-number')?.classList[0]
                        )''')
                        assert not cues or (None not in cues and len(set(cues)) == 1), (
                            'All cards in a diagram need the same kind of visual cue'
                        )
                        panel.screenshot(path=str(out / f'{label}-{width}-diagram-{index + 1}.png'))
                    if page.locator('.footnotes').count():
                        page.locator('.footnotes').screenshot(path=str(out / f'{label}-citations-{width}.png'))
                    if width == 1440 and label in ('how-you-do-it-is-part-of-the-decision', 'socrates', 'close-the-loop'):
                        page.evaluate("document.documentElement.style.fontSize = '200%'")
                        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'{route}: enlarged-text overflow'
                        page.locator('.sc-section').first.screenshot(path=str(out / f'{label}-enlarged-text.png'))
                        page.evaluate("document.documentElement.style.fontSize = ''")
                    page.evaluate('window.scrollTo(0, 0)')

                if route == '/labs/':
                    assert page.locator('.live-demo iframe').get_attribute('src') is None
                    if width in (390, 1440):
                        page.route('https://lanej.io/delivery-time-estimate-viz/', lambda route: route.fulfill(path='scripts/fixtures/embedded-demo.html', content_type='text/html'))
                        page.locator('.live-demo summary').click()
                        page.frame_locator('.live-demo iframe').get_by_role('heading', name='Demo fixture').wait_for()
                        page.locator('.live-demo summary').click()
                        page.wait_for_function("!document.querySelector('.live-demo iframe').hasAttribute('src')")
                        page.unroute('https://lanej.io/delivery-time-estimate-viz/')
                        page.evaluate('window.scrollTo(0, 0)')
                    assert page.locator('#delivery-time, #design-constraints').count() == 2
                    assert page.get_by_role('link', name='Open the experiment', exact=True).get_attribute('href') == 'https://lanej.io/delivery-time-estimate-viz/'
                if route == '/open-source/':
                    assert page.get_by_role('link', name='Documentation', exact=True).get_attribute('href') == 'https://lanej.github.io/dotfiles/'
                    assert page.get_by_role('link', name='Installation guide', exact=True).get_attribute('href') == 'https://lanej.github.io/dotfiles/reference/install/'
                    assert page.locator('.contributions .contribution').count() > 0
                    assert page.locator('#dotfiles, #zellij-client, #viewrule, #wirelit, .github-activity').count() == 5
                    assert page.get_by_role('link', name='Client documentation', exact=True).get_attribute('href') == 'https://lanej.io/zellij-client.nvim/'
                    assert page.get_by_role('link', name='Documentation and live example', exact=True).get_attribute('href') == 'https://lanej.io/wirelit/'
                    days = page.locator('.activity-calendar:visible rect').count()
                    assert 85 <= days <= 91 if width <= 700 else 365 <= days <= 371
                    page.locator('.activity-counts summary').click()
                    assert page.locator('.activity-counts table').is_visible()
                    page.locator('.activity-counts summary').click()
                if route == '/record/':
                    assert page.locator('.contributions').count() == 0
                if route in ('/labs/', '/headland/') and width in (320, 390, 1440):
                    page.evaluate("document.documentElement.style.fontSize = '200%'")
                    verify_header(page, width, allow_wrap=True)
                    if route == '/headland/':
                        verify_sage_palette(page)
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    page.evaluate("document.documentElement.style.fontSize = ''")

                page.locator('.skip-link').evaluate('(a) => a.blur()')
                page.evaluate('window.scrollTo(0, 0)')
                page.screenshot(path=str(out / f'{label}-{width}.png'), full_page=False)
                checks.append({'route': route, 'width': width})

            context.close()
        browser.close()

    (out / 'report.json').write_text(json.dumps({'status': 'passed', 'checks': checks}, indent=2))
    print(json.dumps({'status': 'passed', 'browser_checks': len(checks)}))


if __name__ == '__main__':
    main()
