"""Verify the comparison and the language-specific tool links."""
import copy
import json
import re
import unittest

import build_evaluation_tools as guide
from seo_document import Document, SITE


class ToolGuide(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((guide.ROOT / 'locales/evaluation-tools.json').read_text(encoding='utf-8'))

    def test_bill_and_attempts(self):
        case = self.config['case']
        self.assertEqual((case['requests'], case['minuteCents']), (100, 50))
        a, b = [guide.offer(v, 50, 100) for v in case['offers']]
        self.assertEqual((a['total'], a['unit'], b['total'], b['unit']), (2280, 30, 1800, 24))
        self.assertEqual((a['tries'] - 100, b['tries'] - 100), (20, 0))

    def test_reject_ambiguous_units_and_bad_counts(self):
        for row in [[90, 5, 3, 10], [100, 5, 3, 0], [101, 5, 3, 101],
                    [100, 1, 5, 3], [100, 2, -1, 50], [100, True, 4, 10]]:
            with self.assertRaises(ValueError):
                guide.offer(row, 50, 100)
        changed = copy.deepcopy(self.config)
        changed['case']['offers'].reverse()
        with self.assertRaises(ValueError):
            guide.example(changed, 'en')

    def test_languages(self):
        for lang, prefix in guide.LANG.items():
            url = SITE + prefix + 'tools/'
            text = guide.render(guide.ROOT, self.config, lang)
            page = Document(text)
            self.assertEqual(page.tags('html')[0].get('dir'), 'ltr' if lang == 'en' else 'rtl')
            self.assertFalse(any(s.get('src') for s in page.tags('script')))
            self.assertEqual([x.get('href') for x in page.tags('link') if x.get('rel') == 'canonical'], [url])
            graph = json.loads(page.tags('script')[0].content())['@graph'][0]
            self.assertEqual(graph['author']['@id'], SITE + '#person')
            self.assertEqual(graph['@type'], 'CollectionPage')
            menu = graph['mainEntity']['itemListElement']
            visible = [(a.text(), a.get('href')) for a in page.tags('a') if a.within(lambda p: p.tag == 'strong')]
            self.assertEqual(len(set(visible)), 13)
            self.assertEqual(menu[1]['url'], url + 'ai-api-cost-calculator/')
            self.assertEqual(graph['mainEntity']['numberOfItems'], 13)
            self.assertEqual(graph['dateModified'], self.config['modified'])
            self.assertEqual(visible, [(v['name'], v['url']) for v in menu])
            self.assertEqual(menu[0]['url'], url + ('compare-ai-offers/' if lang == 'ar' else 'ai-agent-cost-calculator/'))
            self.assertTrue(all(v['url'].startswith(SITE + prefix) for v in menu))
            lines = guide.example(self.config, lang)
            self.assertEqual([int(t) for t in re.findall(r'\d+', lines)],
                             [100, 50, 120, 4, 36, 76, 2280, 100, 6, 24, 75, 1800, 30, 24])

    def test_duplicate_destination(self):
        self.config['groups']['files'][1] = 'ai-document-sample'
        with self.assertRaises(ValueError):
            guide.entries(guide.ROOT, self.config, 'en')


if __name__ == '__main__':
    unittest.main()
