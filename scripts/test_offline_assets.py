"""Offline community pack validation; all payloads are synthetic."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import validate_community_packs as validator


class OfflineAssets(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.pack = root / 'packs' / 'demo'
        self.pack.mkdir(parents=True)
        (self.pack / 'LICENSE').write_text('MIT', encoding='utf-8')
        (root / 'schema').mkdir()
        for schema in ('asset-pack-v1.schema.json', 'ir-v1.schema.json'):
            (root / 'schema' / schema).write_bytes((validator.ROOT / 'schema' / schema).read_bytes())
        self.enterContext(patch.object(validator, 'ROOT', root))
        source = self.asset('source', 'widgets/demo.source.json', b'{}', 'original', 'application/json')
        preview = self.asset('cover', 'assets/cover.svg', b'<svg/>', 'preview', 'image/svg+xml')
        font = self.asset('face', 'assets/face.woff', b'fixture', 'font', 'font/woff')
        self.manifest = dict(id='demo', name='Demo', version='1', type='widget_pack',
                             schema='org.ozma.asset-pack/1', license='MIT', widget_ids=['demo'],
                             provenance=dict(type='original', author='test', method='authored'),
                             assets=[source, preview, font], preview=preview['path'])
        self.ir = dict(id='demo', kind='number', binding=dict(metric='value'),
                       source=dict(format='fixture', source_hash=source['sha256'], original=dict(source)),
                       assets=[dict(preview)], fonts=[dict(font, family='Demo')])

    def asset(self, name, path, data, kind, mime):
        target = self.pack / path
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(data)
        return dict(id=name, path=path, sha256=hashlib.sha256(data).hexdigest(),
                    size=len(data), mime=mime, kind=kind, executable=False)

    def validate(self):
        # Always rehash the IR so failures cannot be caused by stale outer checksums.
        widget = self.asset('widget', 'widgets/demo.json', json.dumps(self.ir).encode(),
                            'original', 'application/json')
        manifest = dict(self.manifest, assets=self.manifest['assets'] + [widget])
        (self.pack / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
        validator.validate_pack(self.pack)

    def test_local_references_allow_extensions_and_optional_size(self):
        ref = self.ir['assets'][0]
        del ref['size']
        ref['sha256'] = ref['sha256'].upper()
        self.ir['extensions'] = {'example': {'path': 'not-an-asset'}}
        self.validate()

    def test_preview_and_ir_lists_optional(self):
        del self.manifest['preview'], self.ir['assets'], self.ir['fonts']
        self.validate()

    def test_preview_path_is_not_an_asset_id(self):
        self.manifest['preview'] = self.ir['assets'][0]['id']
        with self.assertRaisesRegex(ValueError, 'cover'):
            self.validate()

    def test_case_mismatch_in_preview_or_ir_reference(self):
        for field, obj, key in [('preview', self.manifest, 'preview'),
                                ('assets', self.ir['assets'][0], 'path'),
                                ('fonts', self.ir['fonts'][0], 'path')]:
            with self.subTest(field=field):
                with patch.dict(obj, {key: obj[key].upper()}):
                    with self.assertRaisesRegex(ValueError, 'ASSETS/'):
                        self.validate()

    def test_mixed_case_font_with_optional_size(self):
        font = self.asset('display', 'assets/Inter.woff2', b'demo', 'font', 'font/woff2')
        self.manifest['assets'].append(font)
        ref = dict(font)
        del ref['size']
        self.ir['fonts'].append(ref)
        self.validate()

    def test_original_size_must_match_when_supplied(self):
        original = self.ir['source']['original']
        original['size'] += 1
        with self.assertRaisesRegex(ValueError, 'source.original.*size'):
            self.validate()
        del original['size']
        self.validate()

    def test_manifest_size_is_required(self):
        del self.manifest['assets'][1]['size']
        with self.assertRaisesRegex(ValueError, 'size mismatch'):
            self.validate()

    def test_missing_preview(self):
        self.manifest['preview'] = 'assets/missing.svg'
        with self.assertRaisesRegex(ValueError, 'missing.svg'):
            self.validate()

    def test_preview_must_be_payload(self):
        self.manifest['preview'] = 'LICENSE'
        with self.assertRaisesRegex(ValueError, 'preview'):
            self.validate()

    def test_preview_cannot_be_pack_directory(self):
        self.manifest['preview'] = '.'
        with self.assertRaisesRegex(ValueError, 'unsafe asset path'):
            self.validate()

    def test_missing_asset(self):
        self.ir['assets'][0]['path'] = 'assets/missing.svg'
        with self.assertRaisesRegex(ValueError, 'missing.svg'):
            self.validate()

    def test_remote_only_font(self):
        self.ir['fonts'][0]['path'] = 'https://example.invalid/face.woff'
        with self.assertRaisesRegex(ValueError, 'face.woff'):
            self.validate()

    def test_wrong_asset_digest(self):
        self.ir['assets'][0]['sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'assets.*cover.svg'):
            self.validate()

    def test_wrong_font_size(self):
        self.ir['fonts'][0]['size'] += 1
        with self.assertRaisesRegex(ValueError, 'fonts.*face.woff'):
            self.validate()


if __name__ == '__main__':
    unittest.main()
