"""Check a short biography as it would appear when quoted on its own."""
import json
from pathlib import Path
import sys
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_press


class PressBiography(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / 'locales/press.json').read_text(encoding='utf-8'))

    def test_heading_counts_characters_before_html_escaping(self):
        for line in ('A & B', 'Ahmadreza Samadi · Dubai', self.data['pages']['en']['short_bio']):
            with self.subTest(line=line):
                self.data['brand']['bios']['en']['short'] = line
                parts = build_press.brand_bios(self.data, 'en')
                heading = self.data['pages']['en']['short_heading']
                self.assertIn(f'<h3 id="bio-short">{heading} · {len(line)} characters</h3>'
                              f'<p>{build_press.mixed(line, "en")}</p>', parts)

    def test_name_is_part_of_the_standalone_biography(self):
        build_press.validate(self.data)
        name = self.data['pages']['en']['name']
        line = self.data['pages']['en']['short_bio']
        self.assertIn(name, line)
        self.assertEqual(line.splitlines(), [line])
        self.assertEqual(len(self.data['brand']['bios']['en']['100'].split()), 100)

    def test_all_downloads_agree(self):
        standalone = ROOT / 'assets/profile/ahmadreza-samadi-bio.txt'
        with zipfile.ZipFile(standalone.with_name('ahmadreza-samadi-profile-kit.zip')) as bundle:
            self.assertEqual(bundle.read(standalone.name), standalone.read_bytes())
        line = self.data['pages']['en']['short_bio']
        self.assertIn('\nSHORT BIOGRAPHY\n\n' + line + '\n\nEXTENDED BIOGRAPHY\n',
                      standalone.read_text(encoding='utf-8'))
        label = self.data['pages']['en']['short_heading']
        for name in ('llms-full.txt', 'press.md'):
            expected = f'### {label} · {len(line)} characters\n\n{line}\n'
            self.assertEqual((ROOT / name).read_text(encoding='utf-8').count(expected), 1, name)


if __name__ == '__main__':
    unittest.main()
