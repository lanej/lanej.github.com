"""Validate generated HTML, feed, links and image bytes; write deployment manifest."""
from email.utils import parsedate_to_datetime
import hashlib
import json
import os
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse
from PIL import Image

class Document(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags = []
        self.feed(text)
    def handle_starttag(self, name, attrs):
        self.tags.append((name, dict(attrs)))
    def select(self, tag, **attrs):
        return [a for n,a in self.tags if n == tag and all(a.get(k) == v for k,v in attrs.items())]

def main(root):
    source = Path('assets/images/josh-lane.webp')
    assert hashlib.sha256(source.read_bytes()).hexdigest() == 'e1505b9e7535ac59efc634f4259fd37d581afaef1e187eae51442899c0313e47', 'Unexpected source photograph bytes'
    assert Path('CNAME').read_bytes() == Path('static/CNAME').read_bytes() == b'lanej.io\n', 'Domain marker mismatch'
    # Safari can discover the domain-root icon even on separately hosted projects.
    assert (root / 'apple-touch-icon.png').is_file(), 'Missing domain-root Apple touch icon'
    touch_bytes = (root / 'apple-touch-icon.png').read_bytes()
    assert touch_bytes == Path('assets/icons/apple-touch-icon.png').read_bytes(), 'Root touch icon is stale; run scripts/build-icons.sh'
    with Image.open(root / 'apple-touch-icon.png') as icon:
        assert icon.size == (180, 180), 'Touch icon must be 180x180'
        assert icon.convert('RGBA').getchannel('A').getextrema() == (255, 255), 'Touch icon must be opaque'
        assert all(icon.convert('RGB').getpixel(point) == (13, 21, 19)
                   for point in ((0, 0), (179, 0), (0, 179), (179, 179))), 'Touch icon must have dark-green corners'
    revision = os.getenv('HUGO_PARAMS_REVISION', 'local')
    aliases = {'/design-system/': '/headland/', '/sage-midnight/': '/headland/'}
    for route in aliases:
        assert (root / route.strip('/') / 'index.html').is_file(), f'Missing redirect for {route}'
    documents = {}
    for path in root.rglob('*.html'):
        text = path.read_text()
        doc = Document(text)
        documents[path] = doc
        route = '/' + path.relative_to(root).as_posix().removesuffix('index.html')
        if route in aliases:
            source_url = 'https://lanej.io' + route
            target = 'https://lanej.io' + aliases[route]
            refresh = doc.select('meta', **{'http-equiv': 'refresh'})
            assert len(refresh) == 1, f'{route}: expected a single redirect'
            delay, separator, url = refresh[0]['content'].partition(';')
            assert delay.strip() == '0' and separator and url.strip().lower().startswith('url='), f'{route}: expected immediate redirect'
            assert urljoin(source_url, url.strip()[4:]) == target, f'{route}: wrong redirect target'
            assert [link.get('href') for link in doc.select('link', rel='canonical')] == [target], f'{route}: wrong canonical'
            assert any(urljoin(source_url, a.get('href', '')) == target for a in doc.select('a')), f'{route}: missing fallback link'
            continue
        touch_links = doc.select('link', rel='apple-touch-icon')
        assert len(touch_links) == 1 and touch_links[0].get('sizes') == '180x180', f'{path}: missing 180px touch icon'
        touch_url = urlparse(touch_links[0].get('href', ''))
        assert not touch_url.scheme and not touch_url.netloc and touch_url.path.startswith('/icons/'), f'{path}: touch icon must be local'
        assert (root / unquote(touch_url.path.lstrip('/'))).read_bytes() == touch_bytes, f'{path}: touch icon differs from root fallback'
        assert doc.select('link', rel='icon', type='image/png', sizes='48x48'), f'{path}: missing browser favicon'
        assert len(doc.select('h1')) == 1, f'{path}: expected one h1'
        assert doc.select('title'), f'{path}: missing title'
        for name in ('description', 'viewport', 'site-revision'):
            assert doc.select('meta', name=name), f'{path}: missing {name}'
        assert doc.select('meta', name='site-revision')[0]['content'] == revision
        for prop in ('og:title', 'og:description', 'og:image', 'og:url'):
            assert doc.select('meta', property=prop), f'{path}: missing {prop}'
        if route == '/headland/':
            assert doc.select('a', href='/headland/code/'), 'Missing code gallery link'
        if route == '/headland/code/':
            samples = [sample for group in json.loads(Path('data/sage_samples.json').read_text()) for sample in group['samples']]
            assert len(doc.select('details', **{'class': 'sage-specimen'})) == len(samples)
            for sample in samples:
                assert doc.select('details', id='sample-' + sample['id']), 'Missing sample'
            roles = {token['role'] for sample in samples for token in sample['tokens'] if 'role' in token}
            assert {attrs['data-sage-role'] for _, attrs in doc.tags if 'data-sage-role' in attrs} == roles
        if route in ('/headland/', '/headland/code/'):
            image = doc.select('meta', property='og:image')[0]['content']
            image_url = urlparse(image)
            assert image_url.path.startswith('/sage/social-preview'), 'Headland must use its branded share image'
            assert image_url.path.endswith('.jpg'), 'Share image must use a widely supported JPEG'
            assert doc.select('meta', name='twitter:image')[0]['content'] == image
            assert doc.select('meta', name='twitter:card')[0]['content'] == 'summary_large_image'
            with Image.open(root / unquote(image_url.path.lstrip('/'))) as card:
                card.load()
                assert card.format == 'JPEG'
                assert card.size == (int(doc.select('meta', property='og:image:width')[0]['content']),
                                     int(doc.select('meta', property='og:image:height')[0]['content']))
        assert doc.select('link', rel='canonical')
        assert doc.select('main', id='main') and doc.select('a', href='#main'), f'{path}: missing skip link'
        assert doc.select('nav', **{'aria-label':'Primary navigation'})
        executable = [a for a in doc.select('script') if a.get('type') != 'application/ld+json']
        has_notes = bool(doc.select('a', **{'class':'footnote-ref'}))
        is_article = bool(doc.select('meta', property='article:published_time'))
        is_labs = path == root / 'labs/index.html'
        assert len(executable) == int(has_notes and is_article) + int(is_labs), f'{path}: script loading mismatch'
        for script in executable:
            asset = urlparse(script.get('src',''))
            prefix = '/js/labs.min.' if is_labs else '/js/citations.min.'
            assert not asset.scheme and not asset.netloc and asset.path.startswith(prefix) and asset.path.endswith('.js'), 'Unexpected executable JavaScript'
            assert 'defer' in script and script.get('integrity','').startswith('sha256-'), 'Script must be deferred, local, and fingerprinted'
            assert is_labs or 'data-citation-previews' in script, 'Citation marker missing'
        assert 'citation-popover' not in text, 'Interactive cards must not replace static endnotes'
        # Decorative marks next to visible labels must stay silent to assistive technology.
        assert all(a.get('alt') or ('alt' in a and a.get('alt') in (None, '') and a.get('aria-hidden') == 'true')
                   for a in doc.select('img')), f'{path}: missing image description'
        for forbidden in ('New writing will appear here', 'Evidence over chronology', 'new-about-josh2.jpg', 'headshot-v4'):
            assert forbidden not in text, f'{path}: leftover placeholder or image'

        if is_article:
            assert not doc.select('time'), f'{path}: article header exposes publication dates'
            assert any('sc-article' in a.get('class', '').split() for a in doc.select('article')), f'{path}: essay bypasses shared format'
            assert len(doc.select('div', **{'class':'sc-section-no'})) == len(doc.select('h2')), f'{path}: a chapter lost its number'
            assert len(doc.select('div', **{'class':'footnotes'})) <= 1, f'{path}: duplicated footnote collection'
            if doc.select('div', **{'class':'article-meta'}):
                assert 'min read' in text, f'{path}: standard article missing reading time'

    unlisted = {path.parent for path, doc in documents.items()
                if doc.select('article', **{'data-visibility': 'unlisted'})}
    def is_unlisted(path):
        return any(path.is_relative_to(directory) for directory in unlisted)
    for path, doc in documents.items():
        if is_unlisted(path):
            assert any('noindex' in a.get('content', '').split(',') for a in doc.select('meta', name='robots')), f'{path}: unlisted page missing noindex'
    for path in root.rglob('*.xml'):
        text = path.read_text()
        for directory in unlisted:
            assert '/' + directory.relative_to(root).as_posix() + '/' not in text, f'{path}: index exposes an unlisted essay'

    for path,doc in documents.items():
        for _,attrs in doc.tags:
            for key in ('href','src'):
                url=attrs.get(key,'')
                parts=urlparse(url)
                if not url or parts.scheme not in ('','https') or (parts.netloc and parts.netloc != 'lanej.io'):
                    continue
                # Project mounts have independent builds and verification. Wirelit
                # is assembled after this Hugo check by build-wirelit.sh.
                if parts.netloc == 'lanej.io' and parts.path == '/dotfiles/design-system/tokens/':
                    continue
                if url in ('https://lanej.io/delivery-time-estimate-viz/', 'https://lanej.io/wirelit/',
                           'https://lanej.io/zellij-client.nvim/', 'https://lanej.io/dotfiles/design-system/sage/',
                           'https://lanej.io/charmed/foundations.html'):
                    continue
                target=root/unquote(parts.path.lstrip('/')) if parts.path.startswith('/') else path.parent/unquote(parts.path)
                if not parts.path: target=path
                if target.is_dir(): target=target/'index.html'
                target=target.resolve()
                assert target.is_relative_to(root), f'{path}: link escapes public output'
                assert target.exists(), f'{path}: broken {url}'
                assert is_unlisted(path) or not is_unlisted(target), f'{path}: public link exposes unlisted content: {url}'
                if parts.fragment and target.suffix=='.html':
                    other=documents.get(target) or Document(target.read_text())
                    assert any(a.get('id')==parts.fragment for _,a in other.tags), f'Missing anchor {url}'
    for path in root.rglob('*'):
        if path.suffix.lower() in ('.jpg','.jpeg','.webp','.png','.gif'):
            with Image.open(path) as image:
                image.load()
                assert image.width>0 and image.height>0, f'Invalid image: {path}'
                if path.name.startswith('josh-lane'):
                    assert image.width==image.height and image.width>=48, f'Portrait dimensions: {path}'
    articles=[p for p in (root/'writing').glob('*/index.html')]
    assert not (root/'writing/index.html').exists() or articles, 'Empty writing section'
    listed_articles=[p for p in articles if not is_unlisted(p)]
    feed=ET.parse(root/'index.xml').getroot()
    items=feed.findall('channel/item')
    assert len(items)==len(listed_articles), 'RSS must include only listed writing'
    if listed_articles:
        archive = documents[root / 'writing/index.html']
        article_links = {urlparse(item.findtext('link')).path for item in items}
        indexed = [link.get('href') for link in archive.select('a') if link.get('href') in article_links]
        assert indexed == [urlparse(item.findtext('link')).path for item in items], 'Archive must list every public essay once, newest first'
        archive_dates = [stamp.get('datetime') for stamp in archive.select('time')]
        feed_dates = [parsedate_to_datetime(item.findtext('pubDate')).date().isoformat() for item in items]
        assert archive_dates == feed_dates, 'Archive publication dates should match the feed'
    for item in items:
        assert item.findtext('title') and item.findtext('pubDate')
        link=item.findtext('link')
        assert link and urlparse(link).path.startswith('/writing/')
        body=item.findtext('{http://purl.org/rss/1.0/modules/content/}encoded')
        assert body, 'RSS must include article text'
        assert '<script' not in body and 'citation-popover' not in body and 'citation-toggle' not in body, 'RSS must not depend on citation JavaScript'
        article=root/urlparse(link).path.lstrip('/')/'index.html'
        assert len(Document(body).select('a', **{'class':'footnote-ref'})) == len(documents[article].select('a', **{'class':'footnote-ref'})), 'RSS lost a footnote reference'
    # The public inventory must not become a directory of unlisted URLs or assets.
    hashes={'/'+str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file() and p.name not in {'build.json','CNAME','.nojekyll'} and not is_unlisted(p)}
    (root/'build.json').write_text(json.dumps({'revision':revision,'files':hashes,'aliases':aliases},sort_keys=True))
    print(f'Passed: {len(documents)} pages, {len(articles)} articles, valid RSS and {len(hashes)} hashed files.')

if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'public').resolve())
