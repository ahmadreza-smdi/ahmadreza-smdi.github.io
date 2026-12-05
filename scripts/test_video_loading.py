"""Protect the article-only loading boundary and preserve player content."""
import unittest

from build_video_loading import transform


class VideoLoadingTests(unittest.TestCase):
    def test_article_film_keeps_poster_controls_sources_and_captions(self):
        source = '<video controls playsinline preload="metadata" poster="/cover.jpg" width="1080" height="1920"><source src="/film.mp4" type="video/mp4"><track src="/captions.vtt" kind="captions"></video>'
        for path in ['writing/example.html', 'fa/writing/example.html', 'ar/writing/example.html']:
            result = transform(source, path)
            self.assertEqual(result, source.replace('preload="metadata"', 'preload="none"'))
            self.assertEqual(transform(result, path), result)

    def test_watch_players_and_other_pages_keep_existing_loading(self):
        source = '<video controls preload="metadata" poster="/cover.jpg"></video>'
        for path in ['watch/example.html', 'watch/embed/example.html', 'index.html', 'work/example.html']:
            self.assertEqual(transform(source, path), source)

    def test_different_initial_views_require_review(self):
        for source in ['<video controls preload="metadata"></video>', '<video autoplay preload="auto" poster="/cover.jpg"></video>']:
            self.assertEqual(transform(source, 'writing/example.html'), source)


if __name__ == '__main__':
    unittest.main()
