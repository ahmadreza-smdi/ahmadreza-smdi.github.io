"""Read-only title checks for a daily family or existing-page maintenance.

Run with the actual helper Release-Prepared.json after hub synchronization and
before commit. This checks current titles, not the helper's pre-sync byte hashes.
It grants no publishing authority or human/native review certification. Length
means Unicode code points after HTML entity decoding and whitespace collapse.
Without a receipt, check changed existing indexable pages against 65 characters.
Daily articles still require the real daily receipt. A separate, explicit
manual study receipt validates two or three staged translations and existing edits.
Both paths cap new titles at 60 characters. Neither authorizes publication.
"""
import argparse
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import unicodedata

ROOT = Path(__file__).absolute().parent.parent


def absolute_path(path):
    if '..' in path.parts:
        raise ValueError('Parent traversal is not permitted')
    return path.absolute()


def open_directory(path):
    """Open each component without following a symlink, including ancestors."""
    path = absolute_path(path)
    fd = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for component in path.parts[1:]:
            next_fd = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                              dir_fd=fd)
            os.close(fd)
            fd = next_fd
        return fd
    except BaseException:
        os.close(fd)
        raise


def read_regular(path):
    path = absolute_path(path)
    parent_fd = open_directory(path.parent)
    try:
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                     dir_fd=parent_fd)
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise ValueError('Input must be a regular file')
            with os.fdopen(fd, 'rb', closefd=False) as stream:
                return stream.read()
        finally:
            os.close(fd)
    finally:
        os.close(parent_fd)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON keys are not permitted')
        result[key] = value
    return result


def git(root, *arguments):
    environment = dict(os.environ, GIT_OPTIONAL_LOCKS='0', GIT_NO_REPLACE_OBJECTS='1')
    return subprocess.check_output(['git', *arguments], cwd=root, env=environment,
                                   stderr=subprocess.DEVNULL).rstrip(b'\n')


class HeadTitle(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.heads = self.head_ends = self.titles = 0
        self.in_head = self.in_title = False
        self.svg_depth = 0
        self.title_parts = []
        self.canonicals = []

    def handle_starttag(self, tag, attrs):
        if self.in_title:
            raise ValueError('Malformed title markup')
        if tag == 'head':
            if self.heads:
                raise ValueError('Exactly one complete head is required')
            self.heads += 1
            self.in_head = True
        elif tag == 'title':
            if not self.in_head and self.svg_depth:
                return  # SVG accessibility text is not the page's head title.
            if not self.in_head or self.titles:
                raise ValueError('Exactly one title inside head is required')
            self.titles += 1
            self.in_title = True
        elif tag == 'svg':
            if self.in_head:
                raise ValueError('SVG content must be outside head')
            self.svg_depth += 1
        elif tag == 'body' and self.in_head:
            raise ValueError('Head must close before body')
        elif tag == 'link':
            values = dict(attrs)
            if any(key == 'rel' and 'canonical' in (value or '').lower().split()
                   for key, value in attrs):
                if not self.in_head or len(values) != len(attrs):
                    raise ValueError('Malformed canonical link')
                self.canonicals.append(values.get('href'))

    def handle_startendtag(self, tag, attrs):
        if tag == 'title' and not self.in_head and self.svg_depth:
            return
        if tag == 'svg':
            if self.in_head:
                raise ValueError('SVG content must be outside head')
            return
        if tag in {'head', 'title'}:
            raise ValueError('Head and title require closing tags')
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag == 'title':
            if not self.in_title:
                if not self.in_head and self.svg_depth:
                    return
                raise ValueError('Malformed title closing tag')
            self.in_title = False
        elif self.in_title:
            raise ValueError('Malformed title markup')
        elif tag == 'head':
            if not self.in_head:
                raise ValueError('Malformed head closing tag')
            self.in_head = False
            self.head_ends += 1
        elif tag == 'svg' and self.svg_depth:
            self.svg_depth -= 1

    def handle_data(self, data):
        if self.in_title:
            self.title_parts.append(data)

    def handle_comment(self, data):
        if self.in_title:
            raise ValueError('Malformed title comment')

    def handle_decl(self, decl):
        if self.in_title:
            raise ValueError('Malformed title declaration')

    def checked_length(self, canonical, max_length=60):
        if (self.heads != 1 or self.head_ends != 1 or self.in_head
                or self.titles != 1 or self.in_title):
            raise ValueError('Exactly one complete head and title are required')
        if self.canonicals != [canonical]:
            raise ValueError('Exactly one matching self-canonical is required')
        title = ' '.join(''.join(self.title_parts).split())
        if not any(not character.isspace()
                   and unicodedata.category(character) not in {'Cc', 'Cf', 'Cs'}
                   for character in title):
            raise ValueError('Title must contain rendered text')
        if len(title) > max_length:
            raise ValueError(f'Title exceeds {max_length} Unicode characters')
        return len(title)


def check(root, receipt_path):
    if receipt_path.name != 'Release-Prepared.json':
        raise ValueError('Use the actual Release-Prepared.json filename')
    receipt_path = absolute_path(receipt_path)
    receipt_bytes = read_regular(receipt_path)
    receipt = json.loads(receipt_bytes.decode('utf-8'), object_pairs_hook=unique_object)
    if not isinstance(receipt, dict):
        raise ValueError('Receipt must be a JSON object')
    if (receipt.get('status') != 'prepared-locally-not-published'
            or receipt.get('automatic_daily_exception') is not True
            or any(receipt.get(key) is not False
                   for key in ('committed', 'pushed', 'liveVerified'))):
        raise ValueError('A live uncommitted automatic daily helper receipt is required')
    slug = receipt.get('slug')
    if not isinstance(slug, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug):
        raise ValueError('Receipt slug must be a safe lowercase stem')
    paths = {lang: prefix + 'writing/' + slug + '.html'
             for lang, prefix in (('en', ''), ('fa', 'fa/'), ('ar', 'ar/'))}
    owned = receipt.get('ownedHashes')
    if not isinstance(owned, dict) or not set(paths.values()) <= set(owned):
        raise ValueError('Receipt must declare all three exact Article paths')
    for relative, digest in owned.items():
        if (not isinstance(relative, str) or relative.startswith('/')
                or '\\' in relative or '..' in Path(relative).parts
                or relative in {'', '.'} or '\0' in relative
                or Path(relative).as_posix() != relative
                or not isinstance(digest, str) or not re.fullmatch(r'[0-9a-f]{64}', digest)):
            raise ValueError('Receipt contains an unsafe path or malformed hash declaration')
    root = absolute_path(root)
    root_fd = open_directory(root)
    os.close(root_fd)
    if Path(os.fsdecode(git(root, 'rev-parse', '--show-toplevel'))) != root:
        raise ValueError('Root must be the Git repository top level')
    head = git(root, 'rev-parse', '--verify', 'HEAD').decode('ascii')
    if not re.fullmatch(r'(?:[0-9a-f]{40}|[0-9a-f]{64})', head) or receipt.get('baseHead') != head:
        raise ValueError('Receipt baseHead is stale or does not match current full HEAD')
    if git(root, 'ls-tree', '-r', '--name-only', '-z', head, '--', *paths.values()):
        raise ValueError('Family paths already exist at base HEAD; historical pages are excluded')
    source_bytes = {}
    lengths = {}
    for lang, relative in paths.items():
        try:
            source_bytes[relative] = read_regular(root / relative)
            parser = HeadTitle()
            parser.feed(source_bytes[relative].decode('utf-8'))
            parser.close()
            lengths[lang] = parser.checked_length('https://a-samadi.com/' + relative)
        except UnicodeError:
            raise ValueError(relative + ': invalid UTF-8') from None
        except OSError:
            raise ValueError(relative + ': missing regular file or unsafe symlink') from None
        except ValueError as error:
            raise ValueError(relative + ': ' + str(error)) from None
        except AssertionError:
            raise ValueError(relative + ': malformed HTML') from None
    if (git(root, 'rev-parse', '--verify', 'HEAD').decode('ascii') != head
            or read_regular(receipt_path) != receipt_bytes
            or any(read_regular(root / relative) != content
                   for relative, content in source_bytes.items())):
        raise ValueError('Receipt, HEAD or new Article bytes changed during checking')
    return lengths


def check_study(root, receipt_path):
    """A manually prepared study has English and Persian pages and may include Arabic outside the daily article tree."""
    root = absolute_path(root)
    receipt_path = absolute_path(receipt_path)
    if receipt_path.name != 'Study-Prepared.json' or receipt_path.is_relative_to(root):
        raise ValueError('Use Study-Prepared.json outside the checkout')
    if Path(os.fsdecode(git(root, 'rev-parse', '--show-toplevel'))) != root:
        raise ValueError('Use the repository root')
    raw = read_regular(receipt_path)
    receipt = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_object)
    if (not isinstance(receipt, dict) or receipt.get('kind') != 'manual-study'
            or receipt.get('status') != 'prepared-locally-not-published'
            or any(receipt.get(k) is not False
                   for k in ('automatic_daily_exception', 'committed', 'pushed', 'liveVerified'))):
        raise ValueError('Expected a manual study preparation record')
    slug = receipt.get('slug')
    if not isinstance(slug, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug):
        raise ValueError('Invalid study name')
    languages = receipt.get('languages', ['en', 'fa'])
    if languages not in (['en', 'fa'], ['en', 'fa', 'ar']):
        raise ValueError('Expected English, Persian and optionally Arabic')
    expected = {('' if code == 'en' else code + '/') + 'studies/' + slug + '/index.html'
                for code in languages}
    head = git(root, 'rev-parse', 'HEAD').decode('ascii')
    if head != receipt.get('baseHead'):
        raise ValueError('Check the base revision and the new study pages')
    if 'translationBase' in receipt:
        # A new Arabic edition may accompany updates of both existing editions.
        # Bind all three pages to this diff and pin the original pair separately.
        arabic = 'ar/studies/' + slug + '/index.html'
        pair = expected - {arabic}
        if (languages != ['en', 'fa', 'ar']
                or set(git(root, 'ls-tree', '-r', '--name-only', head, '--', *expected)
                       .decode().splitlines()) != pair
                or set(git(root, 'diff', '--cached', '--name-only', head, '--', *expected)
                       .decode().splitlines()) != expected):
            raise ValueError('Expected two updated editions and one new Arabic translation')
        original = {p: hashlib.sha256(subprocess.check_output(
            ['git', '--no-replace-objects', 'show', head + ':' + p], cwd=root)).hexdigest()
                    for p in pair}
        if receipt['translationBase'] != original:
            raise ValueError('Check the two original editions before adding a translation')
    elif git(root, 'ls-tree', '-r', head, '--', *expected):
        raise ValueError('Check the base revision and the new study pages')
    pages = receipt.get('ownedHashes')
    if not isinstance(pages, dict) or set(pages) != expected:
        raise ValueError('All declared study languages must appear in the preparation record')
    # Verify the index and the actual files independently of the recorded titles.
    for relative in expected:
        data = read_regular(root / relative)
        if (hashlib.sha256(data).hexdigest() != pages[relative]
                or git(root, 'rev-parse', ':' + relative) != git(root, 'hash-object', '--', relative)):
            raise ValueError('Stage the exact reviewed study files')
    lengths = check_existing(root, study_pages=expected)
    if (not expected.issubset(lengths) or read_regular(receipt_path) != raw
            or git(root, 'rev-parse', 'HEAD').decode('ascii') != head
            or any(hashlib.sha256(read_regular(root / p)).hexdigest() != pages[p] for p in expected)):
        raise ValueError('Missing or changed study inputs')
    return lengths


def check_existing(root, *, study_pages=None):
    """Audit local edits without borrowing or fabricating a daily release receipt."""
    head = git(root, 'rev-parse', 'HEAD')
    paths = git(root, 'diff', '--name-only', '-z', 'HEAD', '--', '*.html')
    untracked = git(root, 'ls-files', '--others', '--exclude-standard', '-z', '--', '*.html')
    from check_weekly_videos import pages as weekly_pages
    weekly = weekly_pages(root) if study_pages is None else set()
    studies = study_pages or set()
    if any(path.decode() not in weekly for path in untracked.split(b'\0') if path):
        raise ValueError('New HTML pages require --release-receipt')
    sources = {}; lengths = {}
    for raw_path in paths.split(b'\0'):
        if not raw_path:
            continue
        relative = raw_path.decode('utf-8')
        try:
            git(root, 'cat-file', '-e', head.decode() + ':' + relative)
        except subprocess.CalledProcessError:
            if relative not in weekly and relative not in studies:
                raise ValueError('New HTML pages require --release-receipt: ' + relative)
        data = read_regular(root / relative)
        sources[relative] = data
        source = data.decode('utf-8')
        if re.search(r'<meta\b[^>]*name=[\"\']robots[\"\'][^>]*content=[\"\'][^\"\']*noindex', source, re.I):
            continue
        parser = HeadTitle(); parser.feed(source); parser.close()
        route = relative[:-10] if relative.endswith('index.html') else relative
        try:
            lengths[relative] = parser.checked_length(
                'https://a-samadi.com/' + route, max_length=60 if relative in studies else 65)
        except ValueError as error:
            raise ValueError(relative + ': ' + str(error))
    if (git(root, 'rev-parse', 'HEAD') != head
            or git(root, 'diff', '--name-only', '-z', 'HEAD', '--', '*.html') != paths
            or git(root, 'ls-files', '--others', '--exclude-standard', '-z', '--', '*.html') != untracked
            or any(read_regular(root / path) != data for path, data in sources.items())):
        raise ValueError('HEAD or HTML files changed during checking')
    return lengths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    receipts = parser.add_mutually_exclusive_group()
    receipts.add_argument('--release-receipt', type=Path)
    receipts.add_argument('--study-receipt', type=Path)
    parser.add_argument('--root', type=Path, default=ROOT,
                        help='Website repository top level; defaults to script parent directory')
    args = parser.parse_args()
    try:
        if args.study_receipt is not None:
            lengths = check_study(args.root, args.study_receipt)
            print(f'PASS: {len(lengths)} titles checked across the manual study and existing pages')
            return 0
        if args.release_receipt is None:
            lengths = check_existing(args.root)
            print(f'PASS: existing-page titles ({len(lengths)} changed indexable pages, limit 65); no files changed')
            return 0
        lengths = check(args.root, args.release_receipt)
    except (ValueError, OSError, UnicodeError, subprocess.CalledProcessError, AssertionError) as error:
        print('FAIL: new daily title check: ' + str(error), file=sys.stderr)
        return 1
    print('PASS: new daily titles (' + ', '.join(lang + ' ' + str(lengths[lang])
          for lang in ('en', 'fa', 'ar')) + ' Unicode characters); no files changed')
    return 0


if __name__ == '__main__':
    sys.exit(main())
