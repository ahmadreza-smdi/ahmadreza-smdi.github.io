"""Mutate small examples to exercise every release guard offline."""
from datetime import date
import unittest

from check_coverage import (Document, PERSON_ID, SITE, blob, breadcrumbs, freeze, identity,
                            languages, markdown, mirror, person, revision, visible_trail)


class CoverageTests(unittest.TestCase):
    def test_profile_employer_expansion(self):
        from copy import deepcopy
        from site_structure import roles_with_employers
        subject = {"@id": PERSON_ID, "@type": "Person", "name": "Ahmadreza Samadi", **identity()}
        original = deepcopy(subject)
        subject["worksFor"] = roles_with_employers(subject["worksFor"])
        person([subject], path="ar/about.html")
        self.assertEqual([r["worksFor"]["name"] for r in subject["worksFor"]],
                         ["Appraiva", "Royal Abraj Group"])
        self.assertNotIn("startDate", subject["worksFor"][0])
        self.assertEqual(subject["worksFor"][1]["startDate"], "2022")
        for field in ("@type", "@id", "name", "url", "description", "other"):
            for i in (0, 1):
                damaged = deepcopy(subject)
                damaged["worksFor"][i]["worksFor"][field] = "changed"
                with self.assertRaises(ValueError):
                    person([damaged], path="ar/about.html")
        for field in ("roleName", "startDate"):
            damaged = deepcopy(subject)
            damaged["worksFor"][0][field] = "changed"
            with self.assertRaises(ValueError):
                person([damaged], path="ar/about.html")
        with self.assertRaises(ValueError):
            person([subject], path="fa/about.html")
        with self.assertRaises(ValueError):
            person([original], path="ar/about.html")
        person([original], path="fa/about.html")

    def test_trail_and_destination(self):
        text = '<main><nav class="byline" aria-label="Breadcrumb"><a href="/">Home</a> / Here</nav></main>'
        path = 'here.html'
        items = visible_trail(text, SITE + path)
        schema = [{"@type": "BreadcrumbList", "itemListElement": items}]
        targets = {SITE, SITE + path}
        breadcrumbs(path, text, schema, targets, False)
        with self.assertRaises(ValueError):
            breadcrumbs(path, text, schema, {SITE + path}, False)
        with self.assertRaises(ValueError):
            breadcrumbs(path, text, [], targets, False)
        items[0]["position"] = 3
        with self.assertRaises(ValueError):
            breadcrumbs(path, text, schema, targets, False)
        breadcrumbs(path, "<main></main>", [], targets, True)
        with self.assertRaises(ValueError):
            breadcrumbs(path, "<main></main>", [], targets, False)

    def test_reciprocity_self_and_default(self):
        group = {"en": SITE, "fa": SITE + "fa/"}
        links = {**group, "x-default": SITE}
        actual = {url: links for url in group.values()}
        targets = set(group.values())
        languages(group, actual, targets)
        for rel in links:
            incomplete = {k: v for k, v in links.items() if k != rel}
            with self.subTest(removed=rel), self.assertRaises(ValueError):
                languages(group, {**actual, SITE: incomplete}, targets)
        with self.assertRaises(ValueError):
            languages(group, actual, {SITE})
        with self.assertRaises(ValueError):
            languages(group, {**actual, SITE + "fa/": {}}, targets)

    def test_identifier_and_roles(self):
        me = {"@type": "Person", "@id": PERSON_ID, "name": "Ahmadreza Samadi", **identity()}
        company = {"@type": "Organization", "name": "Appraiva", "@id": SITE + "#appraiva"}
        person([me, company])
        for key in ("jobTitle", "worksFor", "sameAs", "alternateName", "@id"):
            value = list(reversed(me[key])) if key in ("jobTitle", "worksFor") else "different"
            with self.subTest(field=key), self.assertRaises(ValueError):
                person([{**me, key: value}])
        with self.assertRaises(ValueError):
            person([me, {**company, "@id": SITE + "#another"}])

    def test_mirror_words_dates_and_roles(self):
        raw = ('<html lang="en"><head><title>Profile</title><link rel="canonical" href="' + SITE
               + 'about.html"><script type="application/ld+json">{"@type":"Person","@id":"' + PERSON_ID
               + '","jobTitle":["A","B"],"dateModified":"2026-11-10"}</script></head>'
               + '<body><main><h1>Profile</h1><p>Exact claim</p></main></body></html>')
        output = markdown(raw, "about.html")
        mirror("about.html", raw, output)
        for field in ('Exact claim', '2026-11-10', '["A", "B"]'):
            self.assertIn(field, output)
            with self.subTest(field=field), self.assertRaises(ValueError):
                mirror("about.html", raw, output.replace(field, "changed"))

    def test_date_change_needs_visible_edit(self):
        original = ('<head><script type="application/ld+json">{"dateModified":"2026-10-10"}'
                    '</script></head><main><p>Text</p><time>2026-10-10</time></main>')
        bumped = original.replace("10-10", "11-10")
        revision(Document(original), Document(bumped.replace("Text", "Revised example")))
        with self.assertRaises(ValueError):
            revision(Document(original), Document(bumped))
        with self.assertRaises(ValueError):
            revision(Document(original), Document(bumped.replace("<main>", "<main><nav>New link</nav>")))

    def test_lock_expiry_and_recorded_fact(self):
        hold = {"blob": blob(b"saved"), "until": "2027-01-06"}
        today = date(2027, 1, 5)
        fact = {"page": "p", "previous": hold["blob"], "corrected": blob(b"fixed"),
                "date": "2027-01-05", "source": "https://example.org/report", "fact": "corrected unit"}
        self.assertTrue(freeze("p", b"saved", hold, today))
        self.assertTrue(freeze("p", b"fixed", hold, today, fact))
        self.assertFalse(freeze("p", b"changed", hold, date(2027, 1, 6)))
        for record in (None, fact, {**fact, "source": ""}):
            with self.assertRaises(ValueError):
                freeze("p", b"unexpected", hold, today, record)
        with self.assertRaises(ValueError):
            freeze("p", b"fixed", hold, today, {**fact, "source": ""})


if __name__ == "__main__":
    unittest.main()
