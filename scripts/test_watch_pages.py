"""Exercise independent failure modes using a small fictional captioned film."""
from copy import deepcopy
import unittest
from xml.etree import ElementTree as ET

from check_watch_pages import check_film
from video_moments import clips, seek_action


class WatchTests(unittest.TestCase):
    def setUp(self):
        self.url = 'https://a-samadi.com/watch/test.html'
        self.words = 'One. Two.'
        self.times = [[0.2, 5.1], [5, 9.85]]
        self.names = [{'cue': 1, 'en': 'Opening'}, {'cue': 2, 'en': 'Closing'}]
        self.moments = clips(self.url, 'en', 'PT9.85S', self.times, self.names)
        self.film = dict(name='Test', description='Example', transcript=self.words, duration='PT9.85S',
                         uploadDate='2026-01-01', contentUrl='film.mp4', thumbnailUrl='cover.jpg',
                         potentialAction=seek_action(self.url), hasPart=deepcopy(self.moments))
        self.entries = [ET.fromstring('<video><duration>10</duration><content_loc>film.mp4</content_loc>'
                                      '<title>Test</title><description>Example</description>'
                                      '<thumbnail_loc>cover.jpg</thumbnail_loc>'
                                      '<publication_date>2026-01-01</publication_date></video>')]

    def check(self):
        check_film(self.url, self.film, self.words, 'One. Two.', self.moments, self.entries)

    def test_subtitle_overlap_is_trimmed(self):
        self.check()
        self.assertEqual(self.moments[0]['endOffset'], 5)
        self.assertEqual(self.moments[0]['url'], self.url + '?t=0.2')

    def test_transcript(self):
        self.words = 'Incomplete.'
        with self.assertRaisesRegex(ValueError, 'transcript'):
            self.check()

    def test_clip_fields(self):
        for field, bad in [('startOffset', -1), ('name', ''), ('endOffset', 12), ('url', self.url)]:
            with self.subTest(field=field):
                self.film['hasPart'] = deepcopy(self.moments)
                self.film['hasPart'][0][field] = bad
                with self.assertRaisesRegex(ValueError, 'chapter'):
                    self.check()

    def test_unordered_or_unbounded(self):
        for times in ([[2, 4], [1, 6]], [[1, 3], [3, 11]], [[0, 0], [1, 2]]):
            with self.assertRaises(ValueError):
                clips(self.url, 'en', 'PT10S', times, self.names)

    def test_sitemap_duration_and_entry(self):
        self.entries[0].find('duration').text = '9'
        with self.assertRaisesRegex(ValueError, 'duration'):
            self.check()
        self.entries.clear()
        with self.assertRaisesRegex(ValueError, 'sitemap'):
            self.check()


if __name__ == '__main__':
    unittest.main()
