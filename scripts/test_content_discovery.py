"""Check source fidelity and coverage across RSS, Ask and the curated catalogue."""
import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

import build_feed as feed
import build_ask_index as ask
import build_llms as llms


class DiscoveryTests(unittest.TestCase):
    def test_rss_preserves_article_content_dates_and_includes_carousels(self):
        xml, count = feed.build_feed()
        items = ET.fromstring(xml).findall('./channel/item')
        by_url = {item.findtext('link'): item for item in items}
        self.assertEqual(len(by_url), count)
        for directory, kind, title in [('writing', 'Article', 'headline'), ('carousels', 'CollectionPage', 'name')]:
            for path in (feed.ROOT / directory).glob('*.html'):
                if path.name == 'index.html':
                    continue
                url = feed.BASE + directory + '/' + path.name
                record = feed.PageMetadata(path).record(kind, url, require_feed=kind == 'Article')
                item = by_url[url]
                self.assertEqual(item.findtext('title'), record[title])
                self.assertEqual(item.findtext('description'), record['description'])
                self.assertEqual(item.findtext('pubDate'), feed.format_datetime(feed.publication_time(record['datePublished']), usegmt=True))
                self.assertEqual(item.findtext('guid'), url)

    def test_rss_related_links_are_existing_films_with_matching_media(self):
        xml, _ = feed.build_feed()
        linked = set()
        for item in ET.fromstring(xml).findall('./channel/item'):
            source = llms.page_for(item.findtext('link'))
            media = {r['contentUrl'] for r in feed.PageMetadata(source).records
                     if r.get('@type') == 'VideoObject'}
            for related in item.findall('{%s}link' % feed.ATOM):
                self.assertEqual(related.get('rel'), 'related')
                url = related.get('href')
                self.assertTrue(url.startswith(feed.BASE + 'watch/'))
                target = feed.ROOT / url.removeprefix(feed.BASE)
                self.assertTrue(target.is_file())
                video = [r for r in feed.PageMetadata(target).records if r.get('@type') == 'VideoObject'][0]
                self.assertIn(video['contentUrl'], media)
                linked.add(url)
        self.assertIn(feed.BASE + 'watch/business-ai-evaluation-cases.html', linked)

    def test_ask_resource_directory_preserves_homepage_contract_and_sources(self):
        exporter = ask.Exporter(ask.Path(feed.ROOT))
        data = exporter.build()
        self.assertEqual(data['locales'], [exporter.locale(language) for language in ask.LANGUAGES])
        expected = {url for url in exporter.public_pages
                    if url.startswith(tuple(feed.BASE + p for p in ('writing/', 'watch/', 'carousels/')))
                    and url.endswith('.html') and not url.endswith('/index.html')}
        expected.update(url for url in exporter.public_pages
                        if url.startswith(feed.BASE + 'writing/') and url.endswith('/')
                        and url != feed.BASE + 'writing/')
        self.assertEqual({r['url'] for r in data['published_resources']}, expected)
        self.assertEqual(len(data['published_resources']), len(expected))
        for resource in data['published_resources']:
            metadata = feed.PageMetadata(llms.page_for(resource['url']))
            record = [r for r in metadata.records if r.get('@type') == resource['type']][0]
            if resource['url'] in feed.FIRST_RELEASE:
                self.assertEqual(resource['title'], record['headline'])
                self.assertEqual(resource['date_published'], feed.FIRST_RELEASE[resource['url']])
                self.assertEqual(resource['description'], record['description'])
                continue
            self.assertEqual(resource['description'], record['description'])
            self.assertEqual(resource['date_published'], record.get('datePublished', record.get('uploadDate')))
        exporter.ensure_unchanged()

    def test_directory_articles_have_verified_dates_without_feed_distribution(self):
        expected = {
            'buying-ai-document-tools': 'Thu, 17 Dec 2026 10:58:31 GMT',
            'compare-two-documents': 'Thu, 17 Dec 2026 10:58:31 GMT',
            'when-not-to-use-ai': 'Thu, 17 Dec 2026 11:57:12 GMT',
        }
        items = ET.fromstring(feed.build_feed()[0]).findall('./channel/item')
        by_url = {item.findtext('link'): item for item in items}
        self.assertNotIn(feed.BASE + 'writing/', by_url)
        self.assertEqual(set(feed.FIRST_RELEASE), {feed.BASE + 'writing/' + slug + '/'
                                                   for slug in expected})
        for slug, published in expected.items():
            url = feed.BASE + 'writing/' + slug + '/'
            record = feed.PageMetadata(llms.page_for(url)).record('Article', url, require_feed=False)
            self.assertNotIn(url, by_url)
            published_record = feed.PageMetadata(llms.page_for(url)).published_article(url)
            self.assertEqual(published_record['headline'], record['headline'])
            self.assertEqual(published_record['description'], record['description'])
            self.assertEqual(published_record['author']['name'], 'Ahmadreza Samadi')
            when = feed.publication_time(published_record['datePublished'])
            self.assertEqual(feed.format_datetime(when, usegmt=True), published)
            self.assertNotEqual(feed.publication_time(record['dateCreated']), when)

    def test_directory_article_rejects_conflicts_and_unknown_publication(self):
        url = feed.BASE + 'writing/compare-two-documents/'
        metadata = feed.PageMetadata(llms.page_for(url))
        for change in ({'dateCreated': '2030-01-01'}, {'datePublished': '2020-01-01'},
                       {'author': {'@id': feed.BASE + '#someone-else'}}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                other = copy.deepcopy(metadata)
                next(x for x in other.records if x.get('@type') == 'Article').update(change)
                other.published_article(url)
        with patch.object(feed, 'FIRST_RELEASE', {}), self.assertRaises(ValueError):
            metadata.published_article(url)

    def test_curated_recent_companions_use_publication_date_not_input_order(self):
        def page(day, kind='Article'):
            record = {'@type': kind, 'datePublished': f'2026-10-{day:02d}T21:00:00+03:30'}
            records = [record] + ([{'@type': 'VideoObject'}] if kind == 'Article' else [])
            return '<script type="application/ld+json">' + json.dumps({'@graph': records}) + '</script>'
        pages = {feed.BASE + 'writing/old.html': page(1),
                 feed.BASE + 'carousels/new.html': page(3, 'CollectionPage'),
                 feed.BASE + 'writing/middle.html': page(2)}
        self.assertEqual(llms.recent_companions(pages, 2), {feed.BASE + 'carousels/new.html', feed.BASE + 'writing/middle.html'})
        self.assertEqual(llms.recent_companions(dict(reversed(list(pages.items()))), 2), llms.recent_companions(pages, 2))

    def test_unreviewed_metadata_and_naive_publication_times_fail(self):
        text = '<html lang="en"><link rel="canonical" href="https://wrong.test/"><script type="application/ld+json">' + json.dumps({'@type': 'CollectionPage'}) + '</script>'
        with self.assertRaises(ValueError):
            feed.PageMetadata.from_text(text).record('CollectionPage', feed.BASE + 'carousels/example.html', require_feed=False)
        with self.assertRaises(ValueError):
            feed.publication_time('2026-11-03T14:00:00')


if __name__ == '__main__':
    unittest.main()
