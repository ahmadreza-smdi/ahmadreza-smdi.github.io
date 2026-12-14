"""Read caption boundaries and turn reviewed cue selections into video deep links."""
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import json
import math
import re

PLAYER = '<script defer src="/js/watch-player.js?v=20261009-video2"></script>'
REGISTRY = 'locales/video-moments.json'


def clock(stamp):
    hour, minute, second = stamp.replace(',', '.').split(':')
    return round(3600 * int(hour) + 60 * int(minute) + float(second), 3)


def subtitles(path):
    """Return literal caption words and cue intervals for the site's VTT and SRT files."""
    result = []
    for block in re.split(r'\n\s*\n', Path(path).read_text(encoding='utf-8-sig').strip()):
        if '-->' not in block:
            continue
        lines = block.splitlines()
        index = next(i for i, line in enumerate(lines) if '-->' in line)
        start, end = lines[index].split(' --> ')
        result.append((clock(start), clock(end.split()[0]), ' '.join(lines[index + 1:])))
    return result


def seconds(duration):
    match = re.fullmatch(r'PT(\d+(?:\.\d+)?)S', duration)
    if not match or Decimal(match[1]) <= 0:
        raise ValueError('Expected a positive film duration in seconds')
    return Decimal(match[1])


def sitemap_duration(duration):
    return str(max(1, int(seconds(duration).quantize(Decimal(1), rounding=ROUND_HALF_UP))))


def seek_action(url):
    return {'@type': 'SeekToAction', 'target': url + '?t={seek_to_second_number}',
            'startOffset-input': 'required name=seek_to_second_number'}


def clips(url, lang, duration, times, headings):
    """Use a subtitle's start and the previous subtitle's end, trimming any overlap."""
    if not times or not headings or headings[0]['cue'] != 1:
        raise ValueError('The opening cue needs a chapter')
    limit = float(seconds(duration))
    previous = -1
    for start, end in times:
        if not (math.isfinite(start) and math.isfinite(end) and previous < start < end <= limit and start >= 0):
            raise ValueError('Invalid caption intervals')
        previous = start
    result = []
    for i, row in enumerate(headings):
        first = row['cue'] - 1
        stop = headings[i + 1]['cue'] - 1 if i + 1 < len(headings) else len(times)
        if not (0 <= first < stop <= len(times) and row.get(lang, '').strip()):
            raise ValueError('Missing chapter name or unordered cue number')
        start = times[first][0]
        end = min(times[stop - 1][1], times[stop][0] if stop < len(times) else limit)
        if start >= end or end > limit:
            raise ValueError('Invalid chapter boundary')
        result.append({'@type': 'Clip', 'name': row[lang], 'startOffset': start, 'endOffset': end,
                       'url': f'{url}?t={start}'})
    return result


def weekly_captions(path, lang):
    path = Path(path)
    if path.suffix == '.srt':
        data = subtitles(path)
        return [item[2] for item in data], [list(item[:2]) for item in data]
    if path.suffix == '.json':
        rows = json.loads(path.read_text())
        if not isinstance(rows, list) or not all(isinstance(r, dict) and lang in r for r in rows):
            raise ValueError(f'Expected {lang} caption rows, not platform descriptions')
        times = [[r['start'], r['end']] for r in rows] if rows and 'start' in rows[0] else []
        return [r[lang] for r in rows], times
    if path.suffix == '.md' and re.search(r'(?m)^## (Instagram|YouTube|LinkedIn)', path.read_text()):
        raise ValueError('Use render captions, not social post copy')
    return [line.strip() for line in path.read_text().splitlines() if line.strip()], []


def caption_path(folder, name):
    """Resolve final captions. Keep plain transcripts and older SRT projects supported."""
    root = folder.resolve()
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError('Choose a caption file inside the video folder')
    cues = root / 'build/cues.json'
    if path.name in {'captions.md', 'captions.json', 'lines.json'} and cues.is_file():
        social = ((path.suffix == '.json' and isinstance(json.loads(path.read_text()), dict))
                  or (path.suffix == '.md' and '## YouTube' in path.read_text()))
        if social or path.name == 'lines.json':
            if not cues.resolve().is_relative_to(root):
                raise ValueError('Caption cues outside the video folder')
            if path.name == 'lines.json':
                original, rendered = [json.loads(p.read_text()) for p in (path, cues)]
                for lang in ('en', 'fa'):
                    if [row.get(lang) for row in original] != [row.get(lang) for row in rendered]:
                        raise ValueError('Spoken lines differ from render captions')
            return cues
    return path
