"""Pin the paired comparison, including the conflict that survives four checks."""
import csv
from io import BytesIO, StringIO
from pathlib import Path
from zipfile import ZipFile

from build_topic_hubs import listing_review
import json

root = Path(__file__).resolve().parent.parent
data = json.loads((root / "locales/topic-hubs.json").read_text())
copy, = [copy for hub in data["hubs"] for copy in hub["locales"].values() if "listing_review" in copy]
item = copy["listing_review"]
table = (root / item["table"][1:]).read_bytes()
with ZipFile(BytesIO((root / item["archive"][1:]).read_bytes())) as z:
    assert z.testzip() is None and z.read("summary.csv") == table
    assert len(z.namelist()) == 7
    changes = list(csv.DictReader(StringIO(z.read("changes.csv").decode())))
    assert len(changes) == 155
    wrong, = [r for r in changes if r["retained_by"] == "four_only" and r["correct"] == "no"]
    assert (wrong["language"], wrong["first_pair"], wrong["source"], wrong["destination"],
            wrong["other_pair_sources"]) == ("fa", "balcony+bathroom", "602", "612", "612")
rows = list(csv.DictReader(StringIO(table.decode())))
assert len(rows) == 6
for row in rows:
    assert int(row["four_only"]) == int(row["added_correct"]) + int(row["added_wrong"])
    assert int(row["four_retained"]) == int(row["common"]) + int(row["four_only"])
section = listing_review(copy)
page = (root / "topics/ai-real-estate.html").read_text()
assert page.count(section) == 1 and not listing_review({})
assert all(x in section for x in ["9 of 900", "891", "602", "612", "5 correct", "2 wrong", "6 more"])
assert all(item[k] in section for k in ("archive", "table", "study"))
try:
    listing_review({"listing_review": {**item, "digest": "stale"}})
except ValueError:
    pass
else:
    raise AssertionError("Expected a stale listing comparison to fail")
print("PASS listing review, six paired comparisons and 155 changes")
