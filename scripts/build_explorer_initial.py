"""Generate the study explorer's first alphabetical result page from its full data."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUDGET = 32768


def payload(full):
    data, downloads = full.split(";\nconst DOWNLOADS=", 1)
    burden = json.loads(data.removeprefix("const DATA="))["burden"]
    # The current default starts with US city names in alphabetical order.
    rows = sorted(burden, key=lambda row: row["metro_name"].casefold())
    initial = {"rows": rows[:25], "total": len(rows), "downloads": json.loads(downloads.strip().removesuffix(";"))}
    output = "const EXPLORER_INITIAL=" + json.dumps(initial, ensure_ascii=False, separators=(",", ":")) + ";\n"
    if len(output.encode()) > BUDGET:
        raise ValueError("Explorer first-page data exceeds 32 KiB")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    directory = ROOT / "studies/explorer"
    output = payload((directory / "data.js").read_text())
    initial = directory / "initial.js"
    if args.check:
        if not initial.is_file() or initial.read_text() != output:
            raise SystemExit("Explorer first-page data is missing or stale")
    else:
        initial.write_text(output)
    print(f"PASS explorer first page: {len(output.encode())} bytes")


if __name__ == "__main__":
    main()
