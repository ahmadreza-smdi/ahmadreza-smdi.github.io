"""Small synthetic histories for the offline publication ledger."""
from datetime import date, datetime
import json
from unittest.mock import patch

import changes_since as cs


def check():
    base = '<html><head><title>One</title><link rel="stylesheet" href="css/main.css">' \
           '<script src="js/one.mjs"></script><script type="application/ld+json">' \
           '{"name":"One"}</script></head><body><h1>Page</h1></body></html>'
    blobs = {
        "home": base,
        "home2": base.replace("One", "Two").replace(">Page<", ">Revised<"),
        "css1": '@import "./sizes.css";',
        "sizes": ".one{}",
        "sizes2": ".two{}",
        "js": "import './two.js';",
        "js2": "import './one.mjs';",
        "js3": "export default 42;",
        "other": "<html><body>Other</body></html>",
    }
    start = {"index.html": "home", "other.html": "other", "css/main.css": "css1",
             "css/sizes.css": "sizes", "js/one.mjs": "js", "js/two.js": "js2"}
    update = {**start, "css/sizes.css": "sizes2", "js/two.js": "js3"}
    final = {**start, "index.html": "home2"}
    revisions = {"a": start, "b": update, "c": start, "d": final}
    dates = [("a", 9), ("b", 10), ("c", 10), ("d", 11)]
    history = [(c, datetime(2026, 11, day, 10, tzinfo=cs.TZ)) for c, day in dates]
    with patch.object(cs, "tree", revisions.__getitem__), patch.object(
        cs, "history", lambda ref: history
    ), patch.object(cs.Objects, "read", lambda self, p, oid: cs.describe(p, blobs[oid])), \
            patch.object(cs.Objects, "__exit__", lambda *a: None), \
            patch.object(cs.Objects, "__enter__", lambda self: self):
        day = date(2026, 11, 10)
        rows = list(cs.report(day, day))
        assert len(rows) == 3
        home = next(row for row in rows if row[3] == "index.html")
        assert home[1] == "https://a-samadi.com/" and home[5] == "b c"
        assert home[8] == "css/sizes.css js/two.js"
        assert all(not e["direct"] for e in json.loads(home[9]))
        changes = list(cs.report(date(2026, 11, 11), date(2026, 11, 11)))
        assert len(changes) == 1
        assert set(changes[0][4].split(" | ")) == {"body text", "title/description", "structured data"}
    print("PASS daily publication history, reversal, range boundary and transitive code")


if __name__ == "__main__":
    check()
