"""Verify browser rendering and response bytes on localhost or the live custom domain."""
import argparse
import hashlib
import io
import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse
from PIL import Image
from playwright.sync_api import sync_playwright
from polish_checks import verify_polish

# Phone heights represent usable content space with browser chrome, not full
# device screenshots. The 320x480 case guards the smallest first viewport.
PHONE_VIEWPORTS = [(320, 480), (375, 600), (390, 664), (430, 740)]


def verify_identity_labels(page):
    """Name once in the homepage introduction; use an accessible portrait elsewhere."""
    labels = page.locator(
        '.site-header, .cover-bio h1, .page-header .eyebrow, '
        '.article-meta > *, .site-footer'
    ).all_text_contents()
    count = sum(len(re.findall(r'\bJosh\s+Lane\b', label, re.IGNORECASE)) for label in labels)
    expected = 1 if page.locator('.home-header').count() else 0
    assert count == expected, f'Expected {expected} visible identity labels, found {count}: {labels}'
    return count


def verify_home_opening(page, width, height):
    """Show the complete editorial identity, then writing, before project discovery."""
    def bounds(selector):
        el = page.locator(selector)
        return el.bounding_box() if el.count() else None

    opening = {
        'portrait': bounds('.cover-bio figure'), 'identity': bounds('.cover-bio h1'),
        'intro': bounds('.cover-deck'), 'link': bounds('.site-header nav a[href="/writing/"]'),
        'writing': bounds('.cover-writing'), 'featured': bounds('.cover-story'),
        'projects': bounds('.cover-open-source')
    }
    assert page.locator('.cover-identity h1').inner_text() == 'Josh Lane'
    assert page.locator('.cover-identity + #discover').count() == 1
    for text in (page.title(), page.locator('meta[name="description"]').get_attribute('content'),
                 page.locator('.cover-identity').inner_text()):
        assert 'EasyPost' not in text and 'CTO' not in text, 'Homepage identity is employer-led'
    assert page.locator('.cover-shelves section').evaluate_all(
        '(items) => items.map(el => el.id)'
    ) == ['writing', 'labs', 'open-source'], 'Homepage discovery order changed'

    portrait, identity = opening['portrait'], opening['identity']
    assert 44 <= portrait['width'] <= 88, 'Portrait should stay compact'
    assert 0 <= portrait['y'] and portrait['y'] + portrait['height'] <= height
    assert 0 <= portrait['x'] and portrait['x'] + portrait['width'] <= identity['x']
    if width <= 700:
        assert opening['intro'] is None, 'Phone introduction should be omitted'
        if opening['featured']:
            assert opening['featured']['y'] >= max(portrait['y'] + portrait['height'], identity['y'] + identity['height']), 'Featured essay crowds the identity'
        if opening['link']:
            assert opening['link']['y'] + opening['link']['height'] <= height - 16
    if opening['writing']:
        assert page.locator('.site-header nav a').first.get_attribute('href') == '/writing/'
        assert page.locator('.cover-writing a[href="/writing/"]').count() == 1
        assert page.locator('.cover-writing a[href="/index.xml"]').count() == 1
        entries = page.locator('.cover-entry')
        assert entries.count() <= 3
        assert entries.count() or opening['featured'], 'Missing published writing'
        for item in entries.all():
            assert item.locator('h3 a').get_attribute('href').startswith('/writing/')
            assert item.locator('.entry-description').inner_text().strip()
            assert item.locator('time').is_visible()
            assert re.search(r'\d+ min read', item.locator('.entry-meta').inner_text())
        first = page.locator('.cover-story h2, .cover-entry h3').first.bounding_box()
        assert first['y'] < height, 'First essay title should be visible in the opening viewport'
    if opening['featured']:
        assert page.locator('#discover > :first-child').get_attribute('id') == 'studio-cover'
        assert opening['featured']['y'] + opening['featured']['height'] <= opening['writing']['y'] + 1
    return opening


def verify_diagrams(page, width, out, engine, label):
    """Keep diagram text readable and capture each figure at native pixel density."""
    diagrams = page.locator('[data-essay-diagram]')
    results = []
    for index in range(diagrams.count()):
        diagram = diagrams.nth(index)
        metrics = diagram.evaluate('''el => {
            const r = el.getBoundingClientRect();
            return {name:el.dataset.essayDiagram,left:r.left,right:r.right,
                caption:el.querySelector('figcaption')?.textContent.trim(),
                nodes:[...el.querySelectorAll('.flow-node')].map(n=>({
                    text:n.textContent.trim(),fontSize:parseFloat(getComputedStyle(n).fontSize),
                    clientWidth:n.clientWidth,scrollWidth:n.scrollWidth}))};
        }''')
        assert metrics['left'] >= -1 and metrics['right'] <= width + 1, 'Diagram exceeds viewport'
        assert metrics['caption'], 'Diagram needs a caption'
        assert metrics['nodes'], 'Diagram has no readable nodes'
        for node in metrics['nodes']:
            assert node['fontSize'] >= 13, f'Diagram label too small: {node}'
            assert node['scrollWidth'] <= node['clientWidth'] + 1, f'Diagram label clipped: {node}'
        if width in (390, 1440):
            diagram.screenshot(path=str(out/f'{engine}-{width}-{label}-figure-{index+1}.png'))
        results.append(metrics)
    if results:
        page.evaluate('window.scrollTo(0,0)')
    return results


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--url', default='http://127.0.0.1:8765/')
    parser.add_argument('--output', default='artifacts/local')
    parser.add_argument('--root', default='public')
    parser.add_argument('--engines', default='chromium')
    parser.add_argument('--chromium-path', default='')
    args=parser.parse_args()
    out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
    manifest=json.loads((Path(args.root)/'build.json').read_text())
    live=urlparse(args.url).hostname=='lanej.io'
    report={'url':args.url,'revision':manifest['revision'],'live_custom_domain':live,'checks':[]}
    routes=[('/','home'),('/about/','about'),('/record/','work'),('/404.html','404')]
    if '/headland/index.html' in manifest['files']:
        routes.append(('/headland/', 'headland'))
    if '/writing/index.html' in manifest['files']:
        routes.append(('/writing/','writing'))
        articles=sorted(p for p in manifest['files'] if p.startswith('/writing/') and p.endswith('/index.html') and p!='/writing/index.html')
        routes.extend((p[:-10], 'article-'+p.split('/')[2]) for p in articles)
    with sync_playwright() as pw:
        request=pw.request.new_context()
        for attempt in range(30 if live else 1):
            try:
                result=request.get(urljoin(args.url,'build.json')+'?revision='+manifest['revision'],timeout=15000)
                if result.ok and result.json().get('revision')==manifest['revision']: break
            except Exception:
                pass
            if not live: raise AssertionError('Local manifest unavailable')
            time.sleep(10)
        else: raise AssertionError('Expected revision not visible on lanej.io within five minutes')
        for path,digest in manifest['files'].items():
            for attempt in range(18 if live else 1):
                response=request.get(urljoin(args.url,path),timeout=20000)
                if response.ok and hashlib.sha256(response.body()).hexdigest()==digest: break
                if live: time.sleep(10)
            else: raise AssertionError(f'{path}: HTTP {response.status} or bytes differ from tested build')
            if path.endswith(('.jpg','.jpeg','.webp','.png','.gif')):
                with Image.open(io.BytesIO(response.body())) as image: image.load()
        report['hashed_files_verified']=len(manifest['files'])
        for engine in args.engines.split(','):
            launch={'executable_path':args.chromium_path,'args':['--no-sandbox']} if engine=='chromium' and args.chromium_path else {}
            browser=getattr(pw,engine).launch(**launch)
            viewports = PHONE_VIEWPORTS + ([(700,700),(701,900),(768,900),(1000,900),(1001,900),(1024,900),(1440,900)] if engine=='chromium' else [(701,900),(768,900),(1000,900),(1440,900)])
            for width,height in viewports:
                mobile=width<=700
                context=browser.new_context(viewport={'width':width,'height':height},device_scale_factor=3 if mobile else 1,has_touch=mobile,is_mobile=mobile,color_scheme='dark')
                page=context.new_page(); errors=[]
                page.on('pageerror',lambda error:errors.append(str(error)))
                for route,label in routes:
                    response=page.goto(urljoin(args.url,route),wait_until='networkidle')
                    assert response and (response.ok or (route=='/404.html' and response.status==404)), f'{engine} {route}: navigation failed'
                    page.locator('img').evaluate_all('(imgs)=>{for(const i of imgs)i.loading="eager";return Promise.all(imgs.map(i=>i.decode()))}')
                    # Long article overviews use CSS pixels to stay within WebKit
                    # image limits; phone viewports still render at native DPR=3.
                    if route=='/' or width in (390,1440): page.screenshot(path=str(out/f'{engine}-{width}-{label}-viewport.png'),full_page=False)
                    if width in (390,1440): page.screenshot(path=str(out/f'{engine}-{width}-{label}.png'),full_page=True,scale='css')
                    assert page.locator('meta[name="site-revision"]').get_attribute('content')==manifest['revision'], f'{route}: wrong revision'
                    metrics=page.evaluate('''()=>({width:innerWidth,height:innerHeight,scrollWidth:document.documentElement.scrollWidth,
                    nav:[...document.querySelectorAll('.site-header nav a')].map(a=>({text:a.textContent,height:a.getBoundingClientRect().height})),
                    images:[...document.images].map(i=>{const frame=i.closest('.cover-bio figure,.header-portrait');return {src:i.currentSrc,width:i.getBoundingClientRect().width,height:i.getBoundingClientRect().height,portrait:!!frame,radius:frame?getComputedStyle(frame).borderRadius:null}}),
                    writingTop:document.querySelector('.cover-writing')?.getBoundingClientRect().top})''')
                    metrics['identity_label_count']=verify_identity_labels(page)
                    assert metrics['scrollWidth']<=width, f'{engine} {width} {route}: horizontal overflow'
                    assert all(a['height']>=44 for a in metrics['nav']), 'Small navigation tap targets'
                    assert page.locator('h1').count()==1
                    for image in metrics['images']:
                        if not image['portrait']: continue
                        assert abs(image['width']-image['height'])<2, 'Distorted portrait'
                        assert image['radius']=='50%', 'Portrait is not circular'
                        with Image.open(io.BytesIO(request.get(image['src']).body())) as actual:
                            actual.load()
                            assert actual.width>=image['width']*(2.8 if mobile else 1), 'Insufficient portrait resolution'
                    assert page.locator('.header-portrait').count()==(0 if route=='/' else 1), 'Interior portrait missing or duplicated'
                    assert not page.locator('.portrait-aside').count(), 'Obsolete large interior portrait'
                    if route=='/': metrics['opening']=verify_home_opening(page,width,height)
                    has_writing = '/writing/index.html' in manifest['files']
                    assert bool(page.locator('.site-header a[href="/writing/"]').count())==has_writing, 'Writing navigation state is wrong'
                    if has_writing:
                        assert page.locator('.site-header nav a').first.get_attribute('href')=='/writing/', 'Writing must be first in navigation'
                    if route=='/writing/':
                        assert page.locator('.reading-lead time').is_visible(), 'Latest essay is missing its date'
                    elif route.startswith('/writing/'):
                        assert not page.locator('.article-meta time').count(), 'Article header should not expose publication dates'
                        assert re.search(r'\d+ min read', page.locator('.sc-meta').inner_text()), 'Missing article reading time'
                    metrics['diagrams']=verify_diagrams(page,width,out,engine,label)
                    if route=='/writing/close-the-loop/':
                        assert len(metrics['diagrams'])==2, 'Close the Loop must contain both approved diagrams'
                    page.evaluate('document.activeElement?.blur()'); page.keyboard.press('Tab')
                    assert page.locator('.skip-link').evaluate('(a)=>a===document.activeElement'), 'Skip link not first keyboard target'
                    page.keyboard.press('Enter')
                    assert page.locator('main').evaluate('(m)=>m===document.activeElement'), 'Skip link does not focus main'
                    page.evaluate('window.scrollTo(0,0)'); page.locator('main').evaluate('(m)=>m.blur()')
                    metrics['polish']=verify_polish(page,width,route,out,engine,label)
                    report['checks'].append({'engine':engine,'width':width,'height':height,'page':route,**metrics})
                assert not errors, errors
                context.close()
            browser.close()
        request.dispose()
    report['status']='passed'
    (out/'report.json').write_text(json.dumps(report,indent=2))
    print(json.dumps({'status':'passed','url':args.url,'revision':manifest['revision'],'browser_page_checks':len(report['checks']),'hashed_files':report['hashed_files_verified']}))

if __name__=='__main__':main()
