"""Guard trusted PR selection, SHA pinning, build order, and distinct URL paths."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from threading import Barrier
from unittest.mock import patch
from urllib.request import HTTPRedirectHandler

spec = importlib.util.spec_from_file_location('previews', Path(__file__).with_name('easy-ui-previews.py'))
previews = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previews)
SHA_A = 'a' * 40
SHA_B = 'b' * 40


def pr(number, sha=SHA_A, repository='lanej/easy-ui'):
    return {'number': number, 'head': {'repo': {'full_name': repository}, 'sha': sha}}


class PreviewTests(unittest.TestCase):
    def setUp(self):
        # Selection fixtures must not change when another real PR is preserved.
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        (root / 'data').mkdir()
        self.preserved = root / 'data/easy-ui-previews.json'
        self.preserved.write_text(json.dumps([24, 29]))
        root_patch = patch.object(previews, 'ROOT', root)
        root_patch.start()
        self.addCleanup(root_patch.stop)

    def test_api_token_is_not_sent_to_public_sites_or_redirects(self):
        with patch.dict(previews.os.environ, {'GH_TOKEN': 'test-read-only-token'}, clear=True), patch.object(previews, 'urlopen') as fetch:
            for url in ['https://api.github.com/repos/lanej/easy-ui/pulls',
                        'https://lanej.io/previews/easy-ui/pr-38/revision.txt',
                        'https://api.github.com.example.test/pulls']:
                previews.read(url)
                request = fetch.call_args.args[0]
                expected = 'Bearer test-read-only-token' if url.startswith('https://api.github.com/') else None
                self.assertEqual(request.get_header('Authorization'), expected)
                redirected = HTTPRedirectHandler().redirect_request(
                    request, None, 302, '', {}, 'https://example.test/redirect')
                self.assertIsNone(redirected.get_header('Authorization'))

    def test_github_token_fallback_and_unauthenticated_local_reads(self):
        with patch.object(previews, 'urlopen') as fetch:
            for environment, expected in [({'GITHUB_TOKEN': 'test-fallback'}, 'Bearer test-fallback'), ({}, None)]:
                with patch.dict(previews.os.environ, environment, clear=True):
                    previews.read('https://api.github.com/repos/lanej/easy-ui/pulls')
                    self.assertEqual(fetch.call_args.args[0].get_header('Authorization'), expected)

    def test_trusted_head(self):
        self.assertEqual(previews.trusted_head(pr(29)), (29, SHA_A))

    def test_rejects_fork_before_executing_code(self):
        with self.assertRaisesRegex(AssertionError, 'Unexpected fork'):
            previews.trusted_head(pr(29, repository='other/easy-ui'))

    def test_rejects_invalid_identifiers(self):
        for value in [pr('../29'), pr(29, sha='main'), pr(29, sha='a' * 39)]:
            with self.assertRaises(AssertionError):
                previews.trusted_head(value)

    def test_open_owned_prs_and_preserved_closed_prs(self):
        def read(url):
            values = [pr(29, SHA_B), pr(30, repository='other/easy-ui')] if 'state=open' in url else pr(24)
            return json.dumps(values).encode()
        with patch.object(previews, 'read', side_effect=read):
            self.assertEqual(previews.preview_heads(), [(24, SHA_A), (29, SHA_B)])

    def test_additional_preserved_pr_is_fetched_by_number(self):
        self.preserved.write_text(json.dumps([24, 29, 31]))
        def read(url):
            values = [pr(29, SHA_B)] if 'state=open' in url else pr(int(url.rsplit('/', 1)[-1]))
            return json.dumps(values).encode()
        with patch.object(previews, 'read', side_effect=read) as fetch:
            self.assertEqual(previews.preview_heads(), [(24, SHA_A), (29, SHA_B), (31, SHA_A)])
        self.assertEqual(fetch.call_count, 3)

    def test_follows_pagination(self):
        def read(url):
            values = [pr(number) for number in range(1, 101)] if 'page=1' in url.split('per_page=100&')[-1] else [pr(101)]
            return json.dumps(values).encode()
        with patch.object(previews, 'read', side_effect=read):
            self.assertEqual(len(previews.preview_heads()), 101)

    def test_scope_gate(self):
        for file, expected in [('assets/css/about.css', False),
                               ('content/about.md', False),
                               ('data/easy-ui-previews.json', True),
                               ('scripts/easy-ui-previews.py', True),
                               ('.github/workflows/pages.yml', True)]:
            with patch.object(previews.subprocess, 'run', return_value=SimpleNamespace(stdout=file + '\n')):
                self.assertEqual(previews.needs_build('base'), expected)
        self.assertTrue(previews.needs_build(''))

    def make_storybook(self, sha, output):
        output.mkdir(parents=True)
        for name in (*previews.ENTRYPOINTS, 'assets/chunk.js'):
            path = output / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(sha + name)

    def test_build_revision_uses_isolated_checkout_and_pinned_sha(self):
        commands = []
        def run(command, **kwargs):
            commands.append(command)
            self.assertNotIn('GH_TOKEN', kwargs['env'])
            self.assertNotIn('GITHUB_TOKEN', kwargs['env'])
            if command[:3] == ['npm', 'run', 'build:storybook']:
                self.make_storybook(SHA_A, Path(command[-1]))
        with tempfile.TemporaryDirectory() as temporary:
            with patch.dict(previews.os.environ, {'GH_TOKEN': 'secret', 'GITHUB_TOKEN': 'secret'}), patch.object(previews.subprocess, 'run', side_effect=run):
                previews.build_revision(SHA_A, Path(temporary) / 'storybook')
            self.assertEqual([c[-1] for c in commands if 'checkout' in c], [SHA_A])
            self.assertEqual([c[-1] for c in commands if 'fetch' in c], [SHA_A])
            self.assertEqual([c[2] for c in commands if c[:2] == ['npm', 'run']], ['build', 'build:storybook'])

    def test_parallel_misses_deduplicate_revisions(self):
        barrier = Barrier(2, timeout=3)
        def build(sha, output):
            barrier.wait()
            self.make_storybook(sha, output)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with patch.object(previews, 'recipe', return_value='recipe'), patch.object(previews, 'preview_heads', return_value=[(24, SHA_A), (29, SHA_B), (31, SHA_A)]), patch.object(previews, 'build_revision', side_effect=build) as builder:
                previews.build(root)
                self.assertEqual(builder.call_count, 2)
            records = json.loads((root / 'previews/easy-ui/manifest.json').read_text())['previews']
            self.assertEqual([record['path'] for record in records], ['previews/easy-ui/pr-24/', 'previews/easy-ui/pr-29/', 'previews/easy-ui/pr-31/'])
            for number, sha in [(24, SHA_A), (29, SHA_B), (31, SHA_A)]:
                self.assertEqual((root / f'previews/easy-ui/pr-{number}/revision.txt').read_text().strip(), sha)

    def test_reuse_exact_revision_and_remove_obsolete_paths(self):
        import shutil
        with tempfile.TemporaryDirectory() as temporary:
            prior, current = Path(temporary) / 'prior', Path(temporary) / 'current'
            with patch.object(previews, 'recipe', return_value='recipe'), patch.object(previews, 'build_revision', side_effect=self.make_storybook) as builder:
                with patch.object(previews, 'preview_heads', return_value=[(24, SHA_A), (29, SHA_B)]):
                    previews.build(prior)
                builder.reset_mock()
                with patch.object(previews, 'preview_heads', return_value=[(31, SHA_A)]), patch.object(previews, 'prior_artifact', return_value=123), patch.object(previews, 'restore_artifact', side_effect=lambda _, root: shutil.copytree(prior / 'previews/easy-ui', root, dirs_exist_ok=True)):
                    previews.build(current, reuse=True)
                self.assertEqual(builder.call_count, 0)
            self.assertFalse((current / 'previews/easy-ui/pr-24').exists())
            self.assertEqual((current / 'previews/easy-ui/pr-31/revision.txt').read_text().strip(), SHA_A)
            self.assertEqual((current / 'previews/easy-ui/pr-31/storybook/assets/chunk.js').read_text(), SHA_A + 'assets/chunk.js')

    def test_changed_revision_builds_only_miss_and_corruption_fails(self):
        import shutil
        with tempfile.TemporaryDirectory() as temporary:
            prior, current = Path(temporary) / 'prior', Path(temporary) / 'current'
            with patch.object(previews, 'recipe', return_value='recipe'), patch.object(previews, 'build_revision', side_effect=self.make_storybook) as builder:
                with patch.object(previews, 'preview_heads', return_value=[(24, SHA_A)]):
                    previews.build(prior)
                builder.reset_mock()
                with patch.object(previews, 'preview_heads', return_value=[(24, SHA_A), (29, SHA_B)]), patch.object(previews, 'prior_artifact', return_value=123), patch.object(previews, 'restore_artifact', side_effect=lambda _, root: shutil.copytree(prior / 'previews/easy-ui', root, dirs_exist_ok=True)):
                    previews.build(current, reuse=True)
                    self.assertEqual(builder.call_count, 1)
                    self.assertEqual(builder.call_args.args[0], SHA_B)
                    (prior / 'previews/easy-ui/pr-24/storybook/assets/chunk.js').write_text('bad')
                    with self.assertRaisesRegex(AssertionError, 'Cached Storybook bytes differ'):
                        previews.build(current, reuse=True)

    def test_failed_build_fails_closed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with patch.object(previews, 'recipe', return_value='recipe'), patch.object(previews, 'preview_heads', return_value=[(24, SHA_A)]), patch.object(previews, 'build_revision', side_effect=RuntimeError('build failed')):
                with self.assertRaisesRegex(RuntimeError, 'build failed'):
                    previews.build(root)
            self.assertFalse((root / 'previews/easy-ui/manifest.json').exists())

    def test_artifact_selection_requires_successful_production_attempt(self):
        runs = {'workflow_runs': [
            {'id': 1, 'event': 'pull_request', 'run_attempt': 1},
            {'id': 2, 'event': 'push', 'run_attempt': 2},
            {'id': 3, 'event': 'schedule', 'run_attempt': 1},
        ]}
        def api(path):
            if 'workflows/' in path:
                self.assertIn('branch=master&status=success', path)
                return runs
            if '/2/' in path:
                return {'artifacts': [{'name': 'easy-ui-bundle-key-1', 'id': 22, 'expired': False}]}
            if '/3/' in path:
                return {'artifacts': [{'name': 'easy-ui-bundle-key-1', 'id': 33, 'expired': False}]}
            self.fail('Unexpected producer')
        with patch.object(previews, 'api', side_effect=api):
            self.assertEqual(previews.prior_artifact('key'), 33)


if __name__ == '__main__':
    unittest.main()

