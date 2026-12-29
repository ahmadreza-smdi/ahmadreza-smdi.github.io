"""Check the evidence links and printable download without browser or network access."""
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import build_pilot_checklist as pilot
from seo_document import Document, SITE


class PilotChecklistTest(unittest.TestCase):
    def test_web_and_download_agree(self):
        files = pilot.outputs(pilot.ROOT)
        with ZipFile(io.BytesIO(files[pilot.ROUTE + pilot.PACKAGE])) as z:
            self.assertEqual(len(z.namelist()), 3)
            for lang, prefix in pilot.LANG.items():
                web = Document(files[prefix + pilot.ROUTE + 'index.html'].decode())
                desk = Document(z.read('Checklist-' + lang + '.html').decode())
                self.assertEqual([a.get('href') for a in web.tags('a') if 'download' in a.attrs],
                                 [SITE + pilot.ROUTE + pilot.PACKAGE])
                self.assertTrue(all(node.get('type') == 'application/ld+json' for node in web.tags('script')))
                self.assertFalse(desk.tags('link'))
                self.assertEqual(len(desk.tags('select')), 7)
                self.assertEqual(len(desk.tags('option')), 21)
                targets = [SITE + prefix + 'studies/ai-' + slug + '/#' + key
                           for _, slug, key, _ in pilot.CHECKS]
                for page in [web, desk]:
                    self.assertEqual([e.get('lang') for e in page.tags('html')], [lang])
                    self.assertEqual([a.get('href') for a in page.tags('a')
                                      if '/studies/ai-' in a.get('href')], targets)
                samples = lambda doc: [p.text() for p in doc.tags('p') if p.get('class') == 'sample']
                self.assertEqual(len(samples(web)), 7)
                self.assertEqual(samples(web), samples(desk))

    def test_mismatched_table_stops_output(self):
        cfg = json.loads((pilot.ROOT / 'locales/pilot-checklist.json').read_text(encoding='utf-8'))
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for name in cfg['inputs']:
                dest = root / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes((pilot.ROOT / name).read_bytes())
            self.assertEqual(len(pilot.facts(root, cfg)), 7)
            for name in cfg['inputs']:
                dest = root / name
                original = dest.read_bytes()
                dest.write_bytes(original + b'changed')
                with self.assertRaisesRegex(ValueError, 'Recheck '):
                    pilot.facts(root, cfg)
                dest.write_bytes(original)


if __name__ == '__main__':
    unittest.main()
