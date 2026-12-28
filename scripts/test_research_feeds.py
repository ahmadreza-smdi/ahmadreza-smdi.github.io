"""Exercise standalone Atom entries and localized research discovery offline."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET

import build_research_feeds as feeds
from follow_blocks import transform
from seo_document import Document, SITE


class ResearchTest(unittest.TestCase):
    def test_self_contained_entries(self):
        tree = ET.parse(feeds.ROOT / 'sitemap.xml')
        for lang, (name, _, _) in feeds.LABELS.items():
            feed = ET.fromstring(feeds.render(feeds.ROOT, lang, tree))
            entries = feed.findall('{*}entry')
            self.assertTrue(entries)
            self.assertEqual(len(entries), len({e.findtext('{*}id') for e in entries}))
            for item in entries:
                # A reader may export one entry without the parent feed.
                node = ET.fromstring(ET.tostring(item))
                self.assertEqual(node.findtext('{*}author/{*}name'), name)
                self.assertEqual(node.findtext('{*}author/{*}uri'), feed.findtext('{*}author/{*}uri'))
                by_rel = {e.get('rel'): e for e in node.findall('{*}link')}
                self.assertEqual(node.findtext('{*}id'), by_rel['alternate'].get('href'))
                self.assertTrue(by_rel['related'].get('href').endswith('.ris'))
                self.assertEqual(by_rel['related'].get('hreflang'), lang)
                self.assertIn('RIS', by_rel['related'].get('title'))

    def test_follow_navigation(self):
        for lang in feeds.LABELS:
            prefix = '' if lang == 'en' else lang + '/'
            channel = SITE + prefix + 'studies/business-ai/feed.xml'
            page = feeds.ROOT / prefix / 'studies/ai-property-id-search/index.html'
            source = page.read_text(encoding="utf-8")
            output = transform(source, {})
            self.assertEqual(transform(output, {}), output)
            doc = Document(output)
            self.assertEqual([x.get('href') for x in doc.links('alternate')
                              if x.get('type') == feeds.TYPE], [channel])
            targets = [a for a in doc.tags('a') if a.get('href') == channel]
            self.assertEqual(len(targets), 1)
            self.assertNotIn('me', targets[0].get('rel').split())
            self.assertIn('Atom', targets[0].text())
            other = source.replace(channel, SITE + 'unexpected.xml')
            self.assertNotIn(channel, transform(other, {}))

    def test_reference_rejects_mismatches(self):
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            page = SITE + 'studies/ai-example/'
            doc = Document('<a href="' + page + 'check.ris">Reference</a>')
            target = root / 'studies/ai-example/check.ris'
            target.parent.mkdir(parents=True)
            record = ('TY  - ELEC\nAU  - Samadi, Ahmadreza\nTI  - Demonstration\n'
                      'LA  - en\nUR  - ' + page + '\nER  -\n')
            target.write_text(record, encoding='utf-8')
            self.assertEqual(feeds.reference(root, doc, page, 'en')[0], page + 'check.ris')
            for invalid in [record.replace('Samadi, Ahmadreza', 'Someone else'),
                            record.replace(' - en', ' - ar'), record.replace(page, SITE),
                            record + '\n' + record, record.replace('ER  -', '')]:
                target.write_text(invalid, encoding='utf-8')
                with self.assertRaises(ValueError):
                    feeds.reference(root, doc, page, 'en')

    def test_reference_stays_within_site(self):
        for address in ['https://example.org/cite.ris', SITE + '../other.ris',
                        SITE + 'missing.ris']:
            with self.assertRaises(ValueError):
                feeds.reference(feeds.ROOT, Document('<a href="' + address + '">RIS</a>'),
                                SITE + 'studies/ai-example/', 'en')


if __name__ == '__main__':
    unittest.main()
