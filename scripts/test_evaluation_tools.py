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

    def test_equal_scores(self):
        rows = [[n, int(n > 3), int(n not in (3, 4, 5)), {3: 10, 4: 40, 5: 40}.get(n, 3)]
                for n in range(1, 13)]
        outcome = guide.same_score(rows)
        self.assertEqual((outcome['first'], outcome['second'], outcome['extra']), (16, 90, 74))
        self.assertEqual((outcome['cheaper'], outcome['tied'], outcome['dearer']), (84, 36, 100))
        self.assertEqual((outcome['fixed'], outcome['lost'], outcome['accuracy']), (2, 2, 75))
        swap = guide.same_score([[n, b, a, price] for n, a, b, price in rows])
        self.assertEqual(swap['extra'], -74)
        equal = guide.same_score([[n, a, b, 5] for n, a, b, price in rows])
        self.assertEqual(equal['tied'], 220)
        for pos, bad in [(0, 2), (1, 1), (2, 2), (3, -1), (3, True)]:
            changed = copy.deepcopy(rows)
            changed[0][pos] = bad
            with self.assertRaises(ValueError):
                guide.same_score(changed)
        for lang in guide.LANG:
            section = guide.score_section(guide.ROOT, self.config, lang)
            self.assertEqual(section.count('<a href='), 3)
            self.assertIn('same-score-cases.csv', section)
            self.assertIn('Find.html', section)

    def test_error_cost_by_team(self):
        import csv
        import build_model_comparison as models
        config = json.loads((models.ROOT / 'locales/model-comparison.json').read_text(encoding='utf-8'))
        with (models.ROOT / models.ROUTE / 'weights.csv').open(encoding='utf-8', newline='') as f:
            weights = list(csv.DictReader(f))
        incoming = config['incoming']
        result = models.routing_costs(weights, incoming)
        self.assertEqual((result['refA'], result['refB'], result['destA'], result['destB']),
                         (643, 658, 651, 650))
        self.assertEqual((result['atTie'], result['changes'], result['topicCount']), (649, 10, 77))
        for bad in ([True, 4], [9, 4], [-1, 4], [8, 4, 0]):
            with self.assertRaises(ValueError):
                models.routing_costs(weights, dict(incoming, automatic_top_up=bad))
        with self.assertRaises(ValueError):
            models.routing_costs(weights, {})
        for name, blob in models.outputs(models.ROOT).items():
            self.assertEqual((models.ROOT / name).read_bytes(), blob)

    def test_cost_per_distinct_task(self):
        import csv
        with (guide.ROOT / 'tools/ai-repeat-cost.csv').open(encoding='utf-8', newline='') as f:
            rows = list(csv.DictReader(f))
        key = self.config['repeatCost']['configuration']
        value = guide.cost_by_task(rows, key)
        self.assertEqual(value, dict(passes=156, tasks=57, missed=57, paid=311, runs=456, low=310,
                                     high=321, perRun='2.92', perTask='8.00', perStop='5.46',
                                     orders=24, attempts=96))
        self.assertEqual(value, guide.cost_by_task(rows[::-1], key))
        for bad in (rows[:-1], rows + rows[:1], rows[1:] + rows[1:2]):
            with self.assertRaises(ValueError):
                guide.cost_by_task(bad, key)
        for k, v in [('unit_cost_usd', '2'), ('tasks', '0'), ('first_pass_step1', '-1'),
                     ('all_runs_usd_per_successful_run', '8.00'), ('tasks_ever_passed', '0'),
                     ('stop_at_first_pass_runs', '1'), ('run_order', '1-1-2-3')]:
            edited = copy.deepcopy(rows)
            edited[0][k] = v
            with self.assertRaises(ValueError):
                guide.cost_by_task(edited, key)
        for lang, prefix in guide.LANG.items():
            text = guide.repeat_section(guide.ROOT, self.config, lang)
            self.assertEqual(text.count('<a href='), 5)
            self.assertIn(SITE + prefix + 'studies/business-ai/#cost', text)
            self.assertIn(self.config['languages'][lang]['name'], text)
            self.assertIn('ai-repeat-cost.csv', text)
            self.assertIn('τ²-bench', text)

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
            self.assertEqual(len(set(visible)), 20)
            self.assertEqual(menu[1]['url'], url + 'ai-api-cost-calculator/')
            self.assertEqual(graph['mainEntity']['numberOfItems'], 20)
            self.assertEqual(menu[4]['url'], url + 'ai-agent-review-budget/')
            self.assertEqual(menu[11]['url'], url + 'mrr-calculator/')
            self.assertEqual(menu[12]['url'], url + 'ai-chat-handoff/')
            self.assertEqual(menu[13]['url'], url + 'compare-ai-models/')
            self.assertEqual(menu[14]['url'], url + 'compare-review-queues/')
            self.assertEqual(menu[17]['url'], url + 'ai-sql-join-check/')
            self.assertEqual(menu[-2]['url'], url + 'ai-use-by-firm-size/')
            self.assertEqual(menu[-1]['url'], url + 'ai-use-by-technology/')
            self.assertEqual([x['position'] for x in menu], list(range(1, 21)))
            self.assertEqual(graph['dateModified'], self.config['modified'])
            self.assertEqual(visible, [(v['name'], v['url']) for v in menu])
            self.assertEqual(menu[0]['url'], url + ('compare-ai-offers/' if lang == 'ar' else 'ai-agent-cost-calculator/'))
            self.assertTrue(all(v['url'].startswith(SITE + prefix) for v in menu))
            lines = guide.example(self.config, lang)
            self.assertEqual([int(t) for t in re.findall(r'\d+', lines)],
                             [100, 50, 120, 4, 36, 76, 2280, 100, 6, 24, 75, 1800, 30, 24])

    def test_completion_bounds(self):
        case = self.config['case']
        points = list(guide.finish_bounds(case, 500, 600))
        self.assertEqual(len(points), 25)
        self.assertEqual(points[0], (75, 1, 0, 24, -120, -20))
        self.assertEqual(points[1], (74, 2, 1, 23, -220, 80))
        self.assertEqual(points[-1], (51, 25, 24, 0, -2520, 2380))
        for shared, a, b, neither, start, end in points:
            self.assertEqual(shared + a + b + neither, 100)
            self.assertEqual((shared + a, shared + b), (76, 75))
            self.assertEqual(end - start, 100 * (a + b))
        self.assertTrue(all(x[-2:] == (0, 0) for x in guide.finish_bounds(case, 480, 480)))
        for low, high in ((1, 0), (-1, 0), (False, 50), (100, 120.5)):
            with self.assertRaises(ValueError):
                list(guide.finish_bounds(case, low, high))

    def test_completion_links(self):
        for lang, prefix in guide.LANG.items():
            output = guide.completion(guide.ROOT, self.config, lang)
            urls = [a.get('href') for a in Document(output).tags('a')]
            self.assertEqual(urls[0], SITE + 'tools/' + self.config['finish']['archive'])
            self.assertEqual(urls[1], SITE + prefix + 'studies/ai-retry-cost/#routing')
            self.assertIn('docs/unit-cost/', urls[2])
        self.config['finish']['floorCents'] += 1
        with self.assertRaises(ValueError):
            guide.completion(guide.ROOT, self.config, 'en')

    def test_shared_tool_missing_from_all_three_guides(self):
        guide.check_coverage(guide.ROOT, self.config)
        self.config['groups']['trial'].remove('ai-use-by-technology')
        for d in self.config['languages'].values():
            d['items'].pop()
        with self.assertRaisesRegex(ValueError, 'ai-use-by-technology'):
            guide.check_coverage(guide.ROOT, self.config)

    def test_shared_tool_with_translated_slug(self):
        self.config['groups']['cost'].remove('ai-agent-cost-calculator')
        with self.assertRaisesRegex(ValueError, 'ai-agent-cost-calculator'):
            guide.check_coverage(guide.ROOT, self.config)

    def test_missing_localized_question(self):
        self.config['languages']['fa']['items'].pop()
        with self.assertRaisesRegex(ValueError, 'one label and question'):
            guide.entries(guide.ROOT, self.config, 'fa')

    def test_duplicate_destination(self):
        self.config['groups']['files'][1] = 'ai-document-sample'
        with self.assertRaises(ValueError):
            guide.entries(guide.ROOT, self.config, 'en')


if __name__ == '__main__':
    unittest.main()
