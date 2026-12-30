"""Check the evidence links and printable download without browser or network access."""
import csv
import io
from itertools import product
from collections import Counter
import pilot_outcomes as cases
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
                                      if '/studies/ai-' in a.get('href')],
                                     targets[:1] + [SITE + prefix + cases.ROUTE + '#missing-results'] +
                                     targets[1:5] + [SITE + prefix + 'studies/ai-retry-cost/#verified'] +
                                     targets[5:] if page is web else targets)
                    self.assertEqual(sum(a.get('href') == cases.CHECKER for a in page.tags('a')),
                                     int(page is web))
                samples = lambda doc: [p.text() for p in doc.tags('p') if p.get('class') == 'sample']
                self.assertEqual(len(samples(web)), 7)
                self.assertEqual(samples(web), samples(desk))

    def test_one_queue_can_fail_in_a_smaller_batch(self):
        config = json.loads((pilot.ROOT / 'locales/pilot-checklist.json').read_text(encoding='utf-8'))
        case = pilot.team_example(pilot.ROOT, config)
        self.assertEqual((case['training'], case['total'], case['big'], case['small']), (15, 193, 190, 184))
        self.assertEqual((case['gap'], case['net'], case['spare']), (8, 9, 17))
        self.assertEqual([case[f'test{i}'] for i in range(4)], [67, 72, 44, 1])
        self.assertEqual([case[f'large{i}'] for i in range(4)], [74, 63, 51, 2])
        self.assertEqual(case['bigSwap'] + case['bigAddr'], case['large1'])
        self.assertEqual(case['smallSwap'] + case['smallAddr'], case['test1'])
        with self.assertRaises(ValueError):
            pilot.team_example(pilot.ROOT, dict(config, teamsInput='0' * 64))

    def test_team_links_and_credit(self):
        import build_llms as catalog
        files = pilot.outputs(pilot.ROOT)
        for lang, prefix in pilot.LANG.items():
            raw = files[prefix + pilot.ROUTE + 'index.html'].decode()
            page = Document(raw)
            self.assertEqual(len([s for s in page.tags('section') if s.get('id') == 'teams']), 1)
            self.assertEqual(raw.count('href="#teams"'), 1)
            self.assertIn(pilot.TEAMS_STUDY + pilot.TEAMS_FILES[lang], raw)
            self.assertIn('references/by-result/teams.ris', raw)
            directory = (pilot.ROOT / prefix / 'tools/index.html').read_text(encoding='utf-8')
            for fragment in ('orders', 'teams'):
                self.assertIn('href="' + SITE + prefix + pilot.ROUTE + '#' + fragment + '"', directory)
        for path, (key, _, guards, _) in catalog.REVIEW_STUDIES.items():
            source = (pilot.ROOT / path / 'index.html').read_text(encoding='utf-8')
            links = catalog.review_sources(path)
            line = catalog.source_details(SITE + path, source)
            self.assertTrue(all(x in line for x in [*guards, *links, 'Ahmadreza Samadi']))
            for item in [*guards, *links]:
                with self.assertRaises(ValueError):
                    catalog.source_details(SITE + path, source.replace(item, 'changed'))

    def test_distinct_work(self):
        config = json.loads((pilot.ROOT / 'locales/pilot-checklist.json').read_bytes())
        figures = pilot.distinct_figures(pilot.ROOT, config)
        self.assertEqual(figures, dict(plan=16, photo=4, bill=75, gain=1, value=72, plan_loss=15, photo_loss=3))
        for lang in pilot.LANG:
            section = pilot.distinct_section(pilot.ROOT, config, lang, figures)
            self.assertIn('id="distinct"', section)
            self.assertIn(pilot.DISTINCT_FILE, section)
            self.assertIn(SITE + pilot.LANG[lang] + pilot.DISTINCT_SOURCE + '#verified', section)
        with self.assertRaisesRegex(ValueError, 'request ID archive'):
            pilot.distinct_figures(pilot.ROOT, dict(config, distinctSha256='stale'))

    def test_unresolved_request_is_not_a_saving(self):
        config = json.loads((pilot.ROOT / 'locales/pilot-checklist.json').read_bytes())
        with TemporaryDirectory() as folder:
            root = Path(folder)
            out = root / pilot.ROUTE / pilot.DISTINCT_FILE
            out.parent.mkdir(parents=True)
            for name in ['verified-retries.json', 'handoffs.csv']:
                path = root / pilot.DISTINCT_SOURCE / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes((pilot.ROOT / pilot.DISTINCT_SOURCE / name).read_bytes())
            with ZipFile(pilot.ROOT / pilot.ROUTE / pilot.DISTINCT_FILE) as source, ZipFile(out, 'w') as trial:
                for name in source.namelist():
                    raw = source.read(name)
                    if name == 'request-pairs.csv':
                        changed = raw.replace(b'clarify,,', b'clarify,76,1', 1)
                        self.assertNotEqual(raw, changed)
                        raw = changed
                    trial.writestr(name, raw)
            config['distinctSha256'] = pilot.sha256(out.read_bytes()).hexdigest()
            with self.assertRaisesRegex(ValueError, 'conflicting work types'):
                pilot.distinct_figures(root, config)

    def test_document_example(self):
        config = json.loads((pilot.ROOT / 'locales/pilot-checklist.json').read_text(encoding='utf-8'))
        sample = 'tools/ai-document-sample/'
        files = pilot.outputs(pilot.ROOT)
        for lang, prefix in pilot.LANG.items():
            raw = files[prefix + pilot.ROUTE + 'index.html'].decode()
            href = SITE + prefix + sample + '#chairs'
            self.assertEqual(raw.count(href), 1)
            section = raw.split('<section class="question" id="files"', 1)[1].split('</section>', 1)[0]
            self.assertIn(href, section)
            question = config['languages'][lang]['sample'].format(total=108, silent=13, missed=9)
            self.assertIn(question.translate(str.maketrans('0123456789', config['digits'][lang])), section)
            article = Document((pilot.ROOT / prefix / sample / 'index.html').read_text(encoding='utf-8'))
            self.assertEqual([x.get('href') for x in article.links('canonical')], [href.split('#')[0]])
            self.assertEqual([x.get('lang') for x in article.tags('html')], [lang])
            self.assertEqual(sum(s.get('id') == 'chairs' for s in article.tags('section')), 1)
        with TemporaryDirectory() as folder:
            table = Path(folder) / sample / 'comparison.csv'
            table.parent.mkdir(parents=True)
            table.write_bytes((pilot.ROOT / sample / 'comparison.csv').read_bytes() + b'changed')
            with self.assertRaisesRegex(ValueError, 'Recheck the document sample'):
                pilot.document_example(Path(folder), config, 'en')

    def test_handoff_example(self):
        config = json.loads((pilot.ROOT / 'locales/pilot-checklist.json').read_text(encoding='utf-8'))
        outputs = pilot.outputs(pilot.ROOT)
        for lang, prefix in pilot.LANG.items():
            raw = outputs[prefix + pilot.ROUTE + 'index.html'].decode()
            section = raw.split('<section class="question" id="capacity"', 1)[1].split('</section>', 1)[0]
            self.assertEqual(raw.count('id="human-review"'), 1)
            self.assertIn(pilot.HANDOFF_DIR + pilot.HANDOFF_GUIDES[lang], section)
            message = config['languages'][lang]['handoff'].format(
                total=3080, a=843, b=857, shared=626, lead=14, mistakes=15)
            self.assertIn(message.translate(str.maketrans('0123456789', config['digits'][lang])), section)
        with TemporaryDirectory() as folder:
            table = Path(folder) / pilot.HANDOFF_DATA
            table.parent.mkdir(parents=True)
            table.write_bytes((pilot.ROOT / pilot.HANDOFF_DATA).read_bytes() + b'changed')
            with self.assertRaisesRegex(ValueError, 'Recheck the handoff data'):
                pilot.handoff_example(Path(folder), config, 'en')

    def test_two_missing_grades(self):
        raw, breakdown, resolved = cases.outcome_table(pilot.ROOT)
        entries = list(csv.DictReader(io.StringIO(raw)))
        self.assertEqual(len(entries), 144)
        ids = ['B01', 'B02', 'N01', 'N02', 'D01', 'D02']
        grades = ['pass', 'fail']
        expected = list(product(ids, ids, grades, grades))
        mandatory = {'B02', 'D02'}
        self.assertEqual([(r['missing_a'], r['missing_b'], r['grade_a'], r['grade_b'])
                          for r in entries], expected)
        for r in entries:
            eligible = [s for s in 'ab' if r['missing_' + s] not in mandatory or r['grade_' + s] == 'pass']
            winners = [s for s in eligible if r['grade_' + s] == 'pass'] or eligible
            result = ('tie' if len(winners) == 2 else winners[0].upper() if winners else 'neither')
            self.assertEqual(r['outcome'], result)
            for s, other in [('a', 'b'), ('b', 'a')]:
                self.assertEqual(int(r['settled_by_' + s + '_alone']),
                                 int(s not in eligible and r['missing_' + other] not in mandatory))
        self.assertEqual(Counter(r['outcome'] for r in entries
                                 if r['grade_a'] == r['grade_b'] == 'fail'), breakdown)
        self.assertEqual((breakdown, resolved), ({'A': 8, 'B': 8, 'tie': 16, 'neither': 4}, 16))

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
