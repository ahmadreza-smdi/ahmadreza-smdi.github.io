"""Keep the visible citation, the download and the bibliography in sync."""
from pathlib import Path
from unittest import TestCase, main

from seo_document import SITE, Document
from test_business_references import references, GUIDE

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = {
    'ai-instruction-test': ('en', 'fa', 'ar'),
    'ai-citation-stability': ('en', 'fa', 'ar'),
    'ai-adoption-gap': ('en', 'fa'),
    'ai-summary-missing-clauses': ('en', 'fa'),
    'business-ai-adoption': ('en', 'fa'),
}


class StudyReferences(TestCase):
    def test_cite_one(self):
        seen = set()
        for study, languages in LANGUAGES.items():
            for language in languages:
                with self.subTest(study=study, language=language):
                    prefix = '' if language == 'en' else language + '/'
                    path = f'{prefix}studies/{study}/'
                    url = SITE + path
                    filename = f'samadi-{study}-{language}.ris'
                    href = url + filename
                    self.assertNotIn(filename, seen)
                    seen.add(filename)
                    bundle = ROOT / GUIDE / f'sources-{language}.ris'
                    item, = [r for r in references(bundle.read_text()) if r['UR'] == url]
                    file = ROOT / path / filename
                    self.assertEqual(references(file.read_text()), [item])
                    self.assertEqual(item['LA'], language)
                    self.assertTrue(item['N1'].strip())
                    html = (ROOT / path / 'index.html').read_text()
                    doc = Document(html)
                    links = [a for a in doc.tags('a') if a.get('href') == href]
                    self.assertEqual(len(links), 1)
                    link = links[0]
                    self.assertEqual(link.get('download'), filename)
                    self.assertIn('RIS', link.text())
                    self.assertTrue(link.within(lambda e: e.tag == 'main'))
                    self.assertFalse(link.within(lambda e: e.tag in ('template', 'noscript')
                                                 or 'hidden' in e.attrs or e.get('aria-hidden') == 'true'))
                    head = [a.get('href') for a in doc.tags('link')
                            if a.get('rel') == 'describedby'
                            and a.get('type') == 'application/x-research-info-systems']
                    self.assertEqual(head, [href])
                    author, = doc.meta('author')
                    cites = [p for p in doc.tags('p') if p.text().startswith(author + ' (')
                             and p.within(lambda e: e.tag == 'main')]
                    self.assertEqual(len(cites), 1)
                    self.assertIn(item['TI'], cites[0].text())
                    md = (ROOT / path / 'index.md').read_text()
                    self.assertEqual(md.count(f'[{link.text()}]({href})'), 1)
                    if language == 'en':
                        for name in ('llms.txt', 'llms-full.txt'):
                            self.assertIn(href, (ROOT / name).read_text())
        self.assertEqual(len(seen), 12)


if __name__ == '__main__':
    main()
