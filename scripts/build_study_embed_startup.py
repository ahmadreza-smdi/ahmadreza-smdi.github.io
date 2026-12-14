"""Render the rent/own embed's existing default controls before module startup."""
import argparse
from html import escape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
EMBED = ROOT / "studies/rent-own-2026/embed.html"


def startup(source):
    data = json.loads(re.search(r'<script id="study-data" type="application/json">(.*?)</script>', source, re.S)[1])
    default = data["scenarios"][0]
    fields = []
    for field in data["fields"]:
        key = field["key"]
        value = default[key] * (100 if field.get("percent") else 1)
        maximum = f' max="{escape(str(field["max"]))}"' if "max" in field else ""
        fields.append(
            f'<label>{escape(field["label"])}<input id="{escape(key)}" type="number" min="0"'
            f' step="{escape(str(field.get("step", "any")))}" value="{value}"{maximum}></label>'
        )
    options = "".join(
        f'<option value="{escape(scenario["id"])}">{escape(scenario["label"])}</option>'
        for scenario in data["scenarios"]
    )
    source, count = re.subn(r'(<div id="assumptions">).*?(</div>)', lambda m: m[1] + "".join(fields) + m[2], source, flags=re.S)
    if count != 1:
        raise ValueError("Expected exactly one embed assumption container")
    source, count = re.subn(r'(<select id="preset"[^>]*>).*?(</select>)', lambda m: m[1]+options+m[2], source, flags=re.S)
    if count != 1:
        raise ValueError("Expected exactly one embed preset")
    return source


def check_reservation(html, css):
    selector = ".embed-initial-results:has(#result-body:empty):not([data-rendered])"
    if 'class="table-wrap embed-initial-results"' not in html:
        raise ValueError("Missing initial results wrapper")
    rules = re.findall(re.escape(selector) + r"\s*\{([^}]*)\}", css)
    for height in (69, 65):
        expected = f"min-block-size:calc(20*{height}px+82px)"
        if not any(expected in "".join(rule.split()) for rule in rules):
            raise ValueError("Missing initial results space for a reviewed viewport")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    source = EMBED.read_text()
    result = startup(source)
    if args.check:
        check_reservation(source, EMBED.with_name("study.css").read_text())
        if source != result:
            raise SystemExit("Embed startup controls are missing or stale")
    else:
        EMBED.write_text(result)
    print("PASS embed first-paint controls match the study data")


if __name__ == "__main__":
    main()
