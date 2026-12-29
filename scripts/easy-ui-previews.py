"""Build and verify revision-pinned Easy UI PR Storybooks under lanej.io."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import tempfile
import time
from pathlib import Path, PurePosixPath
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = 'lanej/easy-ui'


def read(url):
    request = Request(url, headers={'User-Agent': 'lanej-storybook-preview', 'Cache-Control': 'no-cache'})
    parts = urlsplit(url)
    if parts.scheme == 'https' and parts.netloc == 'api.github.com':
        token = os.getenv('GH_TOKEN') or os.getenv('GITHUB_TOKEN')
        if token:
            # Do not forward GitHub credentials through redirects or public-site reads.
            request.add_unredirected_header('Authorization', f'Bearer {token}')
    with urlopen(request, timeout=30) as response:
        return response.read()


def trusted_head(pr):
    assert pr['head']['repo'] and pr['head']['repo']['full_name'] == REPOSITORY, 'Unexpected fork'
    assert type(pr['number']) is int and pr['number'] > 0, 'Invalid PR number'
    sha = pr['head']['sha']
    assert re.fullmatch('[0-9a-f]{40}', sha), 'Invalid PR head SHA'
    return pr['number'], sha


def preview_heads():
    preserved = json.loads((ROOT / 'data/easy-ui-previews.json').read_text())
    assert all(type(number) is int and number > 0 for number in preserved)
    heads = {}
    page = 1
    while True:
        prs = json.loads(read(f'https://api.github.com/repos/{REPOSITORY}/pulls?state=open&per_page=100&page={page}'))
        for pr in prs:
            if pr['head']['repo'] and pr['head']['repo']['full_name'] == REPOSITORY:
                number, sha = trusted_head(pr)
                heads[number] = sha
        if len(prs) < 100:
            break
        page += 1
    for number in preserved:
        if number not in heads:
            pr = json.loads(read(f'https://api.github.com/repos/{REPOSITORY}/pulls/{number}'))
            actual, sha = trusted_head(pr)
            assert actual == number, 'Unexpected PR response'
            heads[number] = sha
    return sorted(heads.items())


ENTRYPOINTS = ('index.html', 'iframe.html', 'index.json')
SITE_REPOSITORY = 'lanej/lanej.github.com'
PREVIEW_INPUTS = {
    'data/easy-ui-previews.json', 'scripts/easy-ui-previews.py',
    'scripts/test-easy-ui-previews.py', 'scripts/build-easy-ui-pr-preview.sh',
    '.github/workflows/pages.yml',
}


def needs_build(base):
    if not base:
        return True
    result = subprocess.run(['git', 'diff', '--name-only', base, 'HEAD'],
                            check=True, capture_output=True, text=True)
    return bool(PREVIEW_INPUTS.intersection(result.stdout.splitlines()))


def recipe():
    # The source revision includes Easy UI's lockfile and build configuration.
    # Invalidate when the site-side builder or resolved toolchain changes.
    settings = {
        'builder': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'node': subprocess.check_output(['node', '--version'], text=True).strip(),
        'npm': subprocess.check_output(['npm', '--version'], text=True).strip(),
        'platform': platform.system() + '/' + platform.machine(),
        'runner': os.getenv('ImageOS', platform.platform()),
    }
    return hashlib.sha256(json.dumps(settings, sort_keys=True).encode()).hexdigest()


def api(path):
    return json.loads(read(f'https://api.github.com/repos/{SITE_REPOSITORY}/{path}'))


def prior_artifact(key):
    # Only successful, trusted default-branch production workflows are producers.
    # The published artifact is attempt-specific: do not restore a failed attempt.
    runs = api('actions/workflows/pages.yml/runs?branch=master&status=success&per_page=50')
    for run in runs['workflow_runs']:
        if run['event'] not in ('push', 'schedule', 'workflow_dispatch'):
            continue
        name = f'easy-ui-bundle-{key}-{run["run_attempt"]}'
        artifacts = api(f'actions/runs/{run["id"]}/artifacts?per_page=100')['artifacts']
        matches = [a for a in artifacts if not a['expired'] and a['name'] == name]
        if len(matches) == 1:
            return matches[0]['id']
        if matches:
            raise ValueError('Ambiguous Easy UI artifacts')
    return None


def restore_artifact(artifact_id, root):
    # Stream the archive to disk: retained Storybooks are large.
    request = Request(f'https://api.github.com/repos/{SITE_REPOSITORY}/actions/artifacts/{artifact_id}/zip',
                      headers={'User-Agent': 'lanej-storybook-preview'})
    token = os.getenv('GH_TOKEN') or os.getenv('GITHUB_TOKEN')
    if token:
        request.add_unredirected_header('Authorization', f'Bearer {token}')
    with tempfile.TemporaryFile() as archive:
        with urlopen(request, timeout=60) as response:
            shutil.copyfileobj(response, archive)
        with ZipFile(archive) as zipped:
            for item in zipped.infolist():
                path = PurePosixPath(item.filename)
                assert not path.is_absolute() and '..' not in path.parts, 'Unsafe artifact path'
                assert not stat.S_ISLNK(item.external_attr >> 16), 'Artifact contains symlink'
            zipped.extractall(root)


def tree_hashes(root):
    paths = sorted(root.rglob('*'))
    assert not any(path.is_symlink() for path in paths), 'Storybook contains symlink'
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in paths if p.is_file()}


def verified_records(root, key):
    manifest = json.loads((root / 'manifest.json').read_text())
    assert manifest['recipe'] == key, 'Wrong build recipe'
    records = {}
    for item in manifest['previews']:
        number, sha = item['number'], item['sha']
        assert type(number) is int and number > 0
        assert re.fullmatch('[0-9a-f]{40}', sha)
        assert item['path'] == f'previews/easy-ui/pr-{number}/'
        source = root / f'pr-{number}'
        assert (source / 'revision.txt').read_text().strip() == sha
        hashes = tree_hashes(source / 'storybook')
        assert hashes == item['tree'], 'Cached Storybook bytes differ'
        assert item['files'] == {name: hashes[name] for name in ENTRYPOINTS}
        records[sha] = source / 'storybook'
    return records


def build_revision(sha, output):
    # Each parallel worker has its own checkout and node_modules. npm's
    # content-addressed download cache may be shared; never share build outputs.
    allowed = {'PATH', 'HOME', 'TMPDIR', 'TMP', 'TEMP', 'LANG', 'LC_ALL',
               'SSL_CERT_FILE', 'SSL_CERT_DIR', 'HTTP_PROXY', 'HTTPS_PROXY',
               'NO_PROXY', 'http_proxy', 'https_proxy', 'no_proxy', 'CI'}
    environment = {key: value for key, value in os.environ.items() if key in allowed}
    with tempfile.TemporaryDirectory(prefix='easy-ui-build-') as temporary:
        checkout = Path(temporary) / 'easy-ui'
        subprocess.run(['git', 'init', '--quiet', str(checkout)], check=True, env=environment)
        subprocess.run(['git', '-C', str(checkout), 'fetch', '--quiet', '--depth=1',
                        f'https://github.com/{REPOSITORY}.git', sha], check=True, env=environment)
        subprocess.run(['git', '-C', str(checkout), 'checkout', '--quiet', '--detach', sha],
                       check=True, env=environment)
        subprocess.run(['npm', 'ci', '--no-audit', '--no-fund'], cwd=checkout, check=True, env=environment)
        subprocess.run(['npm', 'run', 'build'], cwd=checkout, check=True, env=environment)
        subprocess.run(['npm', 'run', 'build:storybook', '--', '--output-dir', str(output)],
                       cwd=checkout, check=True, env=environment)
    hashes = tree_hashes(output)
    assert all(name in hashes for name in ENTRYPOINTS), 'Incomplete Storybook'


def build(root, *, reuse=False, workers=2):
    started = time.monotonic()
    heads = preview_heads()
    key = recipe()
    destination = root / 'previews/easy-ui'
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix='easy-ui-previews-') as temporary:
        staging = Path(temporary)
        sources = {}
        if reuse:
            artifact = prior_artifact(key)
            if artifact is not None:
                cached = staging / 'cached'
                cached.mkdir()
                restore_artifact(artifact, cached)
                sources = verified_records(cached, key)
        wanted = {sha for _, sha in heads}
        missing = sorted(wanted - sources.keys())
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {sha: pool.submit(build_revision, sha, staging / sha) for sha in missing}
            for sha, future in futures.items():
                future.result()  # A failed build must stop assembly.
                sources[sha] = staging / sha
        previews = []
        for number, sha in heads:
            output = destination / f'pr-{number}'
            shutil.copytree(sources[sha], output / 'storybook')
            hashes = tree_hashes(output / 'storybook')
            (output / 'revision.txt').write_text(sha + '\n')
            previews.append({'number': number, 'sha': sha, 'path': f'previews/easy-ui/pr-{number}/',
                             'files': {name: hashes[name] for name in ENTRYPOINTS}, 'tree': hashes, 'built': sha in missing,
                             'needs_verify': sha in missing or sources[sha].parent.name != f'pr-{number}'})
        (destination / 'manifest.json').write_text(json.dumps({'recipe': key, 'previews': previews}, indent=2) + '\n')
    print(json.dumps({'easy_ui_previews': len(heads), 'revision_hits': len(wanted) - len(missing),
                      'revision_builds': len(missing), 'workers': workers,
                      'elapsed_seconds': round(time.monotonic() - started, 2)}), flush=True)


def verify(root, base, output, chromium_path, built_only=False):
    from playwright.sync_api import sync_playwright
    output.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((root / 'previews/easy-ui/manifest.json').read_text())
    report = {'url': base, 'previews': []}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(**({'executable_path': chromium_path, 'args': ['--no-sandbox']} if chromium_path else {}))
        try:
            for preview in manifest['previews']:
                if built_only and not preview.get('needs_verify', True):
                    continue
                url = urljoin(base.rstrip('/') + '/', preview['path'])
                for attempt in range(18):
                    try:
                        assert read(url + 'revision.txt').decode().strip() == preview['sha'], 'Stale preview revision'
                        for name, digest in preview['files'].items():
                            assert hashlib.sha256(read(url + 'storybook/' + name)).hexdigest() == digest, f'{name}: unexpected response bytes'
                        break
                    except Exception:
                        if attempt == 17:
                            raise
                        time.sleep(5)
                entries = json.loads(read(url + 'storybook/index.json'))['entries']
                story = next((name for name in ('components-linechart--default', 'components-chart--time-series') if name in entries), None)
                assert story, 'Missing chart story'
                for label, width in [('mobile', 390), ('desktop', 1440)]:
                    # Browser boot can race Pages/CDN propagation after the byte checks.
                    # Retry a fresh page; every successful attempt must pass all checks.
                    for attempt in range(3):
                        page = browser.new_page(viewport={'width': width, 'height': 900})
                        errors = []
                        page.on('pageerror', lambda error: errors.append(str(error)))
                        try:
                            response = page.goto(
                                url + 'storybook/iframe.html?id=' + story +
                                '&viewMode=story&revision=' + preview['sha'],
                                wait_until='networkidle')
                            assert response and response.ok
                            page.locator('#storybook-root [data-chart-state="ready"] svg').first.wait_for(timeout=60000)
                            page.evaluate('document.fonts.ready')
                            assert not errors, errors
                            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Preview overflows horizontally'
                            assert not page.locator('.sb-errordisplay').is_visible(), 'Story failed'
                            page.screenshot(path=str(output / f'pr-{preview["number"]}-{label}.png'), full_page=True)
                            break
                        except Exception:
                            page.screenshot(path=str(output / f'pr-{preview["number"]}-{label}-attempt-{attempt + 1}.png'), full_page=True)
                            if attempt == 2:
                                raise
                            time.sleep(2)
                        finally:
                            page.close()
                report['previews'].append({'number': preview['number'], 'sha': preview['sha'], 'url': url + 'storybook/', 'story': story})
        finally:
            browser.close()
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['build', 'verify', 'recipe', 'needs-build'])
    parser.add_argument('--root', type=Path, default=ROOT / 'public')
    parser.add_argument('--url', default='http://127.0.0.1:8765/')
    parser.add_argument('--output', type=Path, default=ROOT / 'artifacts/easy-ui-previews')
    parser.add_argument('--chromium-path', default='')
    parser.add_argument('--reuse', action='store_true')
    parser.add_argument('--built-only', action='store_true')
    parser.add_argument('--workers', type=int, default=2)
    parser.add_argument('--base', default='')
    args = parser.parse_args()
    if args.command == 'build':
        if args.workers < 1:
            parser.error('--workers must be positive')
        build(args.root.resolve(), reuse=args.reuse, workers=args.workers)
    elif args.command == 'recipe':
        print(recipe())
    elif args.command == 'needs-build':
        print(str(needs_build(args.base)).lower())
    else:
        verify(args.root.resolve(), args.url, args.output, args.chromium_path, args.built_only)


if __name__ == '__main__':
    main()

