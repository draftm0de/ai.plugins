"""Packaging rules of scripts/plugin_payload.py. Managed by plugin-manager; fictional data only."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('plugin_payload', ROOT / 'scripts/plugin_payload.py')
payload_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(payload_module)


class PluginPayloadTests(unittest.TestCase):
    def test_only_named_template_dot_files_are_packaged_and_private_files_are_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            files = {'SKILL.md': '---\nname: example\ndescription: Fictional.\n---\n# Example\n',
                     'templates/site/.gitignore.tpl': 'dist/\n', 'templates/site/public/.gitkeep': '',
                     'templates/site/.secret': 'x', 'templates/site/.hidden/inner.txt': 'x',
                     'templates/site/.gitignore': 'x', 'other/.gitignore.tpl': 'x', 'templates/site/.env.tpl': 'x',
                     'templates/site/sync/.github/workflows/ci.yml': 'x', 'templates/site/sync/.github/other.yml': 'x',
                     'templates/site/.github/workflows/ci.yml': 'x', 'other/sync/.github/workflows/ci.yml': 'x'}
            for relative, text in files.items():
                path = root / 'skills/example' / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
            (root / 'plugin.json').write_text(json.dumps({'name': 'fictional', 'description': 'Fictional',
                'extensions': {'io.draftmode.distribution': {'skillRoot': 'skills', 'catalogs': False}}}))
            previous = payload_module.ROOT
            self.addCleanup(setattr, payload_module, 'ROOT', previous)
            payload_module.ROOT = root
            with self.assertRaisesRegex(ValueError, 'Private file'):    # refused, not skipped
                payload_module.payload()
            (root / 'skills/example/templates/site/.env.tpl').unlink()
            names = set(payload_module.payload()[2])
            self.assertIn('skills/example/templates/site/.gitignore.tpl', names)
            self.assertIn('skills/example/templates/site/public/.gitkeep', names)
            self.assertIn('skills/example/templates/site/sync/.github/workflows/ci.yml', names)
            for blocked in ('templates/site/sync/.github/other.yml', 'templates/site/.github/workflows/ci.yml',
                            'other/sync/.github/workflows/ci.yml', 'templates/site/.secret', 'templates/site/.hidden/inner.txt',
                            'templates/site/.gitignore', 'other/.gitignore.tpl'):
                self.assertNotIn('skills/example/' + blocked, names)

    def test_a_built_package_contains_every_template_file_of_the_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            templates = {
                'setup/templates/seed/.plugins/fictional/index.json': '{}\n',
                'setup/templates/seed/.plugins/fictional/project/overview.md': '# Overview\n',
                'setup/templates/sync/.plugins/fictional/make.mk': 'help:\n',
                'setup/templates/sync/.plugins/fictional/rules/general.md': '# Rules\n',
                'setup/templates/sync/.plugins/fictional/tools/check.py': 'pass\n',
                'setup/templates/section/.plugins/fictional/Makefile': 'help:\n',
                '_shared/templates/seed/.plugins/fictional/notes.md': '# Notes\n',
                '_shared/templates/package/README.md': '# Fictional\n',
            }
            blocked = {
                'setup/templates/.plugins/fictional/no-kind.md': 'x',
                'setup/templates/other/.plugins/fictional/other-kind.md': 'x',
                'setup/templates/sync/nested/.plugins/fictional/too-deep.md': 'x',
                'setup/other/sync/.plugins/fictional/outside-templates.md': 'x',
                'setup/.plugins/fictional/outside-templates.md': 'x',
                'setup/templates/sync/.plugins/fictional/.secret': 'x',
                'setup/templates/sync/.plugins/fictional/.hidden/inner.md': 'x',
                'setup/templates/sync/.plugins/fictional/__pycache__/check.pyc': 'x',
            }
            for relative, text in {'setup/SKILL.md': '---\nname: setup\ndescription: Fictional.\n---\n# Setup\n',
                                   **templates, **blocked}.items():
                path = root / 'skills' / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
            (root / 'plugin.json').write_text(json.dumps({'name': 'fictional', 'description': 'Fictional',
                'extensions': {'io.draftmode.distribution': {'skillRoot': 'skills', 'catalogs': False}}}))
            previous = payload_module.ROOT
            self.addCleanup(setattr, payload_module, 'ROOT', previous)
            payload_module.ROOT = root
            _, portable, claude = payload_module.payload()
            for files in (claude, payload_module.codex_payload(portable)):
                for relative, text in templates.items():
                    self.assertEqual(files.get('skills/' + relative), text.encode(), relative)
                for relative in blocked:
                    self.assertNotIn('skills/' + relative, files)
            for private in ('.env', 'server.key', 'server.pem'):    # refused inside the allowed folder too
                path = root / 'skills/setup/templates/sync/.plugins/fictional' / private
                path.write_text('x')
                with self.assertRaisesRegex(ValueError, 'Private file'):
                    payload_module.payload()
                path.unlink()


if __name__ == '__main__':
    unittest.main()
