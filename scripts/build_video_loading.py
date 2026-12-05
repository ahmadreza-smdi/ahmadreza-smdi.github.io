"""Keep article films idle until readers choose to play them. Manual only."""
from pathlib import Path
import re
import sys

from check_internal_links import site_pages

ROOT = Path(__file__).resolve().parents[1]
VIDEO = re.compile(r'<video\b[^>]*>', re.I)
PRELOAD = re.compile(r'\s+preload\s*=\s*([\"\']).*?\1', re.I)


def article_path(relative):
    parts = Path(relative).parts
    return bool(parts) and (parts[0] == 'writing' or
                           (len(parts) > 1 and parts[0] in {'fa', 'ar'} and parts[1] == 'writing'))


def transform(source, relative):
    if not article_path(relative):
        return source

    def idle(match):
        tag = match[0]
        # An autoplay player or one without a poster has a different first view.
        # Leave it for explicit review rather than silently changing that view.
        if re.search(r'\sautoplay(?:\s|=|>)', tag, re.I) or not re.search(r'\sposter\s*=', tag, re.I):
            return tag
        if PRELOAD.search(tag):
            return PRELOAD.sub(' preload="none"', tag, count=1)
        return tag[:-1] + ' preload="none">'

    return VIDEO.sub(idle, source)


def main():
    check = '--check' in sys.argv
    changed = []
    for file in site_pages(ROOT):
        relative = file.relative_to(ROOT).as_posix()
        before = file.read_text()
        after = transform(before, relative)
        if after != before:
            changed.append(relative)
            if not check:
                if file.read_text() != before:
                    raise RuntimeError(f'Concurrent change: {relative}')
                file.write_text(after)
    print(('STALE' if check and changed else 'PASS') + f' article video loading: {len(changed)} changes')
    if check and changed:
        print('\n'.join(changed))
        raise SystemExit(1)


if __name__ == '__main__':
    main()
