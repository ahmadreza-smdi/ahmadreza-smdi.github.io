"""Check watch pages against exact subtitle words, approved cue boundaries and video discovery."""
import json
from pathlib import Path
from xml.etree import ElementTree

from seo_document import Document, nodes, public_url
from video_moments import PLAYER, REGISTRY, clips, seek_action, sitemap_duration, subtitles

ROOT = Path(__file__).resolve().parents[1]


def check_film(url, film, visible, transcript, moments, entries):
    if not visible or film.get('transcript') != transcript or visible != transcript:
        raise ValueError("watch transcript differs from captions")
    if film.get('hasPart', []) != moments or film.get('potentialAction') != seek_action(url):
        raise ValueError("chapter names, times, seek action or URLs differ")
    if len(entries) != 1:
        raise ValueError("expected one video sitemap entry")
    wanted = {'duration': sitemap_duration(film['duration']), 'thumbnail_loc': film['thumbnailUrl'],
              'title': film['name'], 'description': film['description'], 'content_loc': film['contentUrl'],
              'publication_date': film['uploadDate']}
    for key, text in wanted.items():
        if [node.text for node in entries[0].findall('{*}' + key)] != [text]:
            raise ValueError(f"video sitemap mismatch for {key}")


def inspect(root=ROOT):
    registry = json.loads((root / REGISTRY).read_text())
    sitemap = ElementTree.parse(root / 'sitemap.xml')
    entries = {}
    for entry in sitemap.findall('{*}url'):
        entries.setdefault(entry.findtext('{*}loc'), []).extend(entry.findall('{*}video'))
    pages = sorted(path for sub in ('watch', 'fa/watch', 'ar/watch') for path in (root / sub).glob('*.html'))
    if not pages or {p.stem for p in pages} != registry.keys():
        raise ValueError("watch inventory differs from chapter registry")
    for path in pages:
        rel = path.relative_to(root).as_posix()
        slug = path.stem
        url = public_url(rel)
        text = path.read_text()
        doc = Document(text)
        lang = doc.tags('html')[0].get('lang')
        if text.count(PLAYER) != 1 or text.count('<video data-watch-player ') != 1:
            raise ValueError(f'{rel} needs the timestamp player')
        data = registry[slug]
        if slug.startswith('weekly-'):
            source = root / 'assets/weekly' / slug.removeprefix('weekly-') / 'transcripts.json'
            lines = json.loads(source.read_text())[lang]
            times = data.get('times', [])
            if times and len(times) != len(lines):
                raise ValueError(f'{rel} has missing caption times')
            if not times and data != {'reason': 'No timestamped captions'}:
                raise ValueError(f'{rel} needs timestamp evidence or an explicit reason')
        else:
            cues = subtitles(root / 'assets/writing' / slug / 'captions-en.vtt')
            times, lines = [x[:2] for x in cues], [x[2] for x in cues]
            if not times:
                raise ValueError(f'{rel} has an empty caption track')
        film, = [n for block in doc.blocks() for n in nodes(json.loads(block)) if n.get('@type') == 'VideoObject']
        visible = ' '.join(p.text() for p in doc.tags('p')
                           if p.within(lambda n: n.tag == 'details' and 'watch-transcript' in n.get('class').split()))
        try:
            moments = clips(url, lang, film['duration'], times, data['headings']) if times else []
            check_film(url, film, visible, ' '.join(lines), moments, entries.get(url, []))
        except (KeyError, ValueError) as exc:
            raise ValueError(f'{rel}: {exc}') from exc
        yield rel, film, moments


if __name__ == '__main__':
    items = list(inspect())
    print(f"PASS: {len(items)} watch pages with transcripts, players and sitemap metadata, "
          f"{sum(len(r[2]) for r in items)} captioned key moments")
