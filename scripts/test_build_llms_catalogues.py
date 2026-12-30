"""The curated map and complete catalogue must remain truthful and independently checked."""
import contextlib
import io
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

import build_llms as catalog


class Catalogues(unittest.TestCase):
    def test_support_rules_cite_their_own_results(self):
        full = catalog.build()['llms-full.txt']
        for target, values in [
            (catalog.SUPPORT_ACCURACY_GUIDE, ('2,040', '2,267', '2,041', '813', 'No reviewers were tested.')),
            (catalog.QUEUE_COMPARISON_GUIDE, ('351', '226', '231', '201', '98', '103',
                                             'No human corrections were measured.')),
        ]:
            link = '](' + target + ')'
            self.assertEqual(full.count(link), 1)
            line, = [line for line in full.splitlines() if link in line]
            for value in ('Ahmadreza Samadi', '3,080', 'BANKING77') + values:
                self.assertIn(value, line)
            self.assertIn('/blob/', target)
            self.assertTrue(target.endswith('/README.md'))

    def test_press_handoffs_keep_the_calculation_and_context(self):
        full = catalog.build()['llms-full.txt']
        line, = [line for line in full.splitlines() if 'For 448 requests' in line]
        for field in ('Ahmadreza Samadi', '3,080', '843', '857', '626', 'No staff were tested.'):
            self.assertIn(field, line)
        for link in catalog.REVIEW_LIST_SOURCES:
            self.assertEqual(full.count('](' + link + ')'), 1)
            self.assertIn('](' + link + ')', line)

    def test_press_order_counts_keep_the_time_assumption_and_citation(self):
        full = catalog.build()['llms-full.txt']
        line, = [line for line in full.splitlines() if '696 order change requests' in line]
        for field in ('Ahmadreza Samadi', '403 of 456', 'simulated GPT-4.1', 'one minute per check',
                      '4 hours and 53 minutes', 'No reviewers were timed.'):
            self.assertIn(field, line)
        for link in catalog.ORDER_REVIEW_SOURCES:
            self.assertEqual(full.count('](' + link + ')'), 1)
            self.assertIn('](' + link + ')', line)

    def test_supplier_files_stay_beside_the_case_in_the_full_text(self):
        outputs = catalog.build()
        full, brief = outputs['llms-full.txt'], outputs['llms.txt']
        self.assertNotIn(catalog.VENDOR_GUIDE, brief)
        self.assertEqual(full.count(catalog.VENDOR_GUIDE), 9)
        for path, pair in catalog.VENDOR_FILES.items():
            first, second = [catalog.VENDOR_GUIDE + 'en/' + code + '.txt' for code in pair]
            self.assertEqual(full.count(first), 1)
            self.assertEqual(full.count(second), 1)
            line, = [line for line in full.splitlines() if first in line]
            self.assertIn(second, line)
            self.assertIn(catalog.VENDOR_GUIDE + 'README.md', line)
            self.assertIn('Ahmadreza Samadi', line)
            self.assertIn('fictional', line)

    def test_supplementary_resources_stay_with_their_studies(self):
        pages = dict(catalog.entries())
        outputs = catalog.build()
        for path, names in catalog.FULL_RESOURCES.items():
            self.assertIn(path, catalog.BUSINESS_PATHS)
            url = catalog.BASE + path
            short = catalog.source_details(url, pages[url])
            full = catalog.source_details(url, pages[url], full=True)
            self.assertIn(full, outputs['llms-full.txt'])
            self.assertNotIn(full, outputs['llms.txt'])
            for name in names:
                target = catalog.urljoin(url, name)
                self.assertEqual(full.count('](' + target + ')'), 1)
                self.assertNotIn('](' + target + ')', short)

    def test_full_catalogue_rejects_lost_and_duplicate_sources(self):
        path = 'studies/ai-document-conflicts/'
        url = catalog.BASE + path
        text = dict(catalog.entries())[url]
        self.assertIn('rubric.md', catalog.FULL_RESOURCES[path])
        with self.assertRaisesRegex(ValueError, 'Missing study download'):
            catalog.source_details(url, text.replace('rubric.md', 'removed.md'), full=True)
        with patch.dict(catalog.FULL_RESOURCES, {path: ('rubric.md', './rubric.md')}):
            with self.assertRaisesRegex(ValueError, 'listed twice'):
                catalog.source_details(url, text, full=True)

    def test_complete_catalogue_covers_each_english_canonical_once(self):
        outputs = catalog.build()
        for url, _ in catalog.entries():
            if catalog.section(url):
                self.assertEqual(outputs['llms-full.txt'].count('](' + url + ')'), 1, url)

    def test_curated_resources_and_film_companions(self):
        outputs = catalog.build()
        primary = outputs['llms.txt']
        self.assertEqual(len(catalog.CORE_PATHS), len(set(catalog.CORE_PATHS)))
        self.assertTrue(25 <= len(catalog.CORE_PATHS) <= 30)
        for path in catalog.CORE_PATHS:
            self.assertEqual(primary.count('](' + catalog.BASE + path + ')'), 1, path)
        self.assertIn('## Films', primary)
        self.assertIn('/watch/weekly-', primary)
        self.assertIn('(article + [film]', primary)
        self.assertIn('## Films', outputs['llms-full.txt'])
        self.assertIn('](https://a-samadi.com/llms-full.txt)', primary)

    def test_business_reading_path_keeps_sources_scope_and_directory(self):
        pages = dict(catalog.entries())
        for output in catalog.build().values():
            intro, section = output.split('## Business AI in practice\n')
            section = section.split('\n## ', 1)[0]
            self.assertIn('Ahmadreza Samadi', intro)
            self.assertEqual(1, section.count(catalog.BASE + 'studies/business-ai/sources-en.ris'))
            self.assertNotIn('## Page and Markdown directory', intro)
            self.assertEqual([catalog.BASE + path for path in catalog.BUSINESS_PATHS],
                             re.findall(r'^- \[.*?\]\(([^)]+)\)', section, re.M))
            for claim in ('48 fictional document conflicts', 'short English records',
                          'AI scoring only. No human review.', 'same provider',
                          'The starting figures are invented.', '0.625 per accepted result',
                          'Among non-users who had considered AI', '12 countries',
                          '23 of 60 fictional cases', 'It does not measure AI accuracy.',
                          'the 26 EU countries with unflagged estimates', 'the gap widened in percentage points',
                          '20 extra minutes of review', 'four fewer accepted results',
                          'No AI model was tested in this example.', 'Check missed stops separately',
                          'the last three messages contain the deciding instruction', 'No model was scored.',
                          'The guessing rule missed one explicit stop.', 'These are scripted replies.',
                          'Four pairs of answers cited exactly the same set of links', 'five of the 24 pairs look more similar',
                          '36 of 70 sequences', 'the result of the save'):
                self.assertIn(claim, section)
            for path in catalog.BUSINESS_PATHS:
                url = catalog.BASE + path
                self.assertEqual(output.count('](' + url + ')'), 1)
                self.assertIn(catalog.meta(pages[url], 'description'), section)
            # Preserve every HTML and Markdown destination in every language.
            urls = set(re.findall(r'\]\((https://a-samadi\.com/[^)]*)\)', output))
            self.assertFalse(set(pages) - urls)
            self.assertFalse({catalog.BASE + catalog.mirror_path(path)
                              for path in catalog.PAGES} - urls)

    def test_support_simulation_and_photo_records_keep_their_limits(self):
        pages = dict(catalog.entries())
        for output in catalog.build().values():
            section = output.split('## Business AI in practice\n', 1)[1].split('\n## ', 1)[0]
            self.assertIn('](https://a-samadi.com/tools/ai-support-retest/)', section)
            self.assertIn('one split of a GPT-4.1 simulation', section)
            self.assertIn('cannot predict customer incidents', section)
            self.assertIn('This analysis has no independent review or endorsement.', section)
            self.assertIn('In this fictional AI test', output)
            self.assertIn('It cannot tell which building appears in a photo.', output)
            self.assertIn('](https://a-samadi.com/assets/resources/samadi-photo-returns-v1.csv)', output)
            self.assertIn('](https://a-samadi.com/assets/resources/Samadi-Photo-Returns-1.0.zip)', output)
        for path, guard in [('tools/ai-support-retest/', 'cannot predict customer incidents'),
                            ('writing/property-data-enrichment.html', 'It cannot tell which building')]:
            url = catalog.BASE + path
            self.assertIn(guard, pages[url])
            with self.assertRaises(ValueError):
                catalog.source_details(url, pages[url].replace(guard, 'removed'))

    def test_sales_evidence_stays_with_its_limit(self):
        for output in catalog.build().values():
            line, = [v for v in output.splitlines() if 'In 111 of 157 tests' in v]
            self.assertIn('Ahmadreza Samadi', line)
            self.assertIn('](https://doi.org/10.24432/C5J30W)', line)
            self.assertIn('](https://github.com/ahmadreza-smdi/ai-decision-check/blob/comparable-sales-v1.0.0/property/comparables/README.md)', line)
            self.assertIn('It cannot establish duplicate sales or estimate current prices.', line)
        url = catalog.BASE + 'writing/property-data-enrichment.html'
        text = catalog.page_for(url).read_text()
        for term in ('https://doi.org/10.24432/C5J30W', 'In 111 of 157 tests', 'It cannot establish duplicate sales'):
            with self.subTest(term=term), self.assertRaises(ValueError):
                catalog.source_details(url, text.replace(term, 'missing'))

    def test_valuation_review_keeps_the_cases_outside_the_list(self):
        for output in catalog.build().values():
            line, = [v for v in output.splitlines() if '13 large errors and left 24 out' in v]
            self.assertIn('Ahmadreza Samadi', line)
            self.assertIn('](https://github.com/ahmadreza-smdi/ai-decision-check/blob/valuation-review-v1.0.0/property/review/README.md)', line)
            self.assertIn('](https://github.com/ahmadreza-smdi/ai-decision-check/blob/valuation-review-v1.0.0/property/review/results.csv)', line)
            self.assertIn('Selection does not show how many errors a reviewer would correct.', line)
        url = catalog.BASE + 'writing/property-data-enrichment.html'
        text = catalog.page_for(url).read_text()
        for term in ('https://github.com/ahmadreza-smdi/ai-decision-check/blob/valuation-review-v1.0.0/property/review/README.md', 'https://github.com/ahmadreza-smdi/ai-decision-check/blob/valuation-review-v1.0.0/property/review/results.csv',
                     '37 estimates missed', '13 large errors and left 24 out',
                     'put 9 large errors', 'Selection does not show'):
            with self.subTest(term=term), self.assertRaises(ValueError):
                catalog.source_details(url, text.replace(term, 'missing'))

    def test_missing_qualification_or_download_stops_the_builder(self):
        url = catalog.BASE + 'studies/ai-document-conflicts/'
        src = catalog.page_for(url).read_text()
        for phrase in ('No human review.', 'breakdown.csv', 'rebuild.zip'):
            with self.subTest(phrase=phrase), self.assertRaises(ValueError):
                catalog.source_details(url, src.replace(phrase, ''))
        invisible = src.replace('No human review.', '').replace(
            '</main>', '<p hidden>No human review.</p></main>')
        with self.assertRaises(ValueError):
            catalog.source_details(url, invisible)

    def test_companion_uses_video_source_instead_of_first_link(self):
        pages = dict(catalog.entries())
        films = catalog.film_destinations(pages)
        for slug, expected in (('agent-workflow-shared-bottlenecks', True),
                               ('structured-output-source-checks', True),
                               ('ai-research-examination-understanding', True),
                               ('ai-cost-per-verified-result', False)):
            source = pages[catalog.BASE + 'writing/' + slug + '.html']
            destination = catalog.BASE + 'watch/' + slug + '.html' if expected else None
            other = '<a href="/watch/ai-agents-shared-notebook.html">Related film</a>'
            self.assertEqual(catalog.companion_film(other + source, films), destination)
        # Two watch URLs must never silently compete for one media file.
        url = catalog.BASE + 'watch/agent-workflow-shared-bottlenecks.html'
        second = catalog.BASE + 'watch/duplicate.html'
        with self.assertRaisesRegex(ValueError, 'Ambiguous watch page'):
            catalog.film_destinations({url: pages[url], second: pages[url].replace(url, second)})

    def test_article_companions_agree_with_the_published_feed(self):
        import xml.etree.ElementTree as ET
        feed = ET.parse(catalog.ROOT / 'writing/feed.xml')
        pages = dict(catalog.entries())
        films = catalog.film_destinations(pages)
        for item in feed.findall('./channel/item'):
            url = item.findtext('link')
            if url.startswith(catalog.BASE + 'writing/'):
                urls = [a.get('href') for a in item.findall('{http://www.w3.org/2005/Atom}link')
                        if a.get('rel') == 'related']
                value = catalog.companion_film(pages[url], films)
                self.assertEqual([value] if value else [], urls, url)

    def test_source_qualifications_are_not_silently_truncated(self):
        for value in ('Only nine short words cannot describe this safely yet', 'word ' * 31):
            with self.assertRaises(ValueError):
                catalog.description(value, 'https://example.test/')
        value = 'This fictional example explains a budget without claiming any measured business result.'
        self.assertEqual(catalog.description(value, 'https://example.test/'), value)

    def test_reviewed_long_sources_keep_complete_fictional_sentences(self):
        for source, sentence in catalog.REVIEWED_DESCRIPTION_SENTENCES.items():
            self.assertGreater(len(source.split()), 30)
            self.assertTrue(source.startswith(sentence))
            self.assertTrue(sentence.endswith('.'))
            self.assertIn('fictional', sentence)
            self.assertEqual(catalog.description(source, 'https://example.test/'), sentence)
            with self.assertRaises(ValueError):
                catalog.description(source + ' Changed source.', 'https://example.test/')

    def test_correct_groups_and_unchanged_identity(self):
        self.assertEqual(catalog.section(catalog.BASE + 'studies/rent-burden/'), 'Studies')
        self.assertEqual(catalog.section(catalog.BASE + 'carousels/example.html'), 'Explainers')
        for output in catalog.build().values():
            self.assertTrue(output.startswith('# Ahmadreza Samadi\n\n> ' + catalog.SUMMARY))
            self.assertNotIn('## Four main topics', output)
            self.assertNotIn('not stated', output)
            self.assertNotIn('threads.', output.lower())
        self.assertEqual([p[0] for p in catalog.PROFILES[:3]], ['GitHub', 'YouTube', 'DEV'])

    def test_every_link_entry_has_ten_to_thirty_description_words(self):
        for output in catalog.build().values():
            for line in output.splitlines():
                if line.startswith('- ['):
                    copy = line.split('): ', 1)[1]
                    self.assertTrue(10 <= len(copy.split()) <= 30, line)

    def test_check_detects_stale_full_output_when_curated_is_current(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'llms.txt').write_text('curated')
            (root / 'llms-full.txt').write_text('stale')
            with patch.object(catalog, 'ROOT', root), patch.object(catalog, 'build', return_value={
                    'llms.txt': 'curated', 'llms-full.txt': 'complete'}), patch('sys.argv', ['build_llms.py', '--check']):
                with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as result:
                    catalog.main()
                self.assertEqual(result.exception.code, 1)


if __name__ == '__main__':
    unittest.main()
