"""Build the English facts sheet with the original portrait, layout and live links.

The only design source in the repository is the October PDF. Supply that exact
template as the first argument and a separate destination as the second.
Requires pypdf. No network access.
"""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import argparse

TEMPLATE_SHA256 = "ed936749f74ea12790d27fc49dc6bebd1f33f0869af2c55f4a5fb8291fedf58c"
PUBLISHED_SHA256 = "cf65f6fdf6c5bde23826af65ab9f5fcc3a4ab90cc8d431126776e382aa9f58b3"
SUMMARY = "I build AI products around real business problems."


def build(template):
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import ByteStringObject, NumberObject
    if sha256(template).hexdigest() != TEMPLATE_SHA256:
        raise ValueError("Expected the original one-page October 2026 template")
    writer = PdfWriter(clone_from=PdfReader(BytesIO(template)))
    page = writer.pages[0]
    content = page.get_contents()
    matches = [i for i, (args, op) in enumerate(content.operations)
               if op == b"Tj" and str(args[0]) == "Also known as Ahmad Samadi"]
    if len(matches) != 1:
        raise ValueError("The template must have exactly one alias line")
    # Place the brand line under the alias, inside the name panel.
    i = matches[0] + 1
    content.operations[i:i] = [
        ([NumberObject(0), NumberObject(-15)], b"Td"),
        ([ByteStringObject(SUMMARY.encode("ascii"))], b"Tj"),
    ]
    # Current edition labels.
    replacements = {
        "01 / Co-Founder & Technical Lead, Appraiva": "01 / Co-Founder & CTO at Appraiva",
        "October 2023-present \x01 Cleveland, Ohio, US \x01 Remote from Dubai": "Co-founder since October 2023 \x01 Cleveland, Ohio, US \x01 Remote from Dubai",
        "OFFICIAL FACTS / OCTOBER 2026": "OFFICIAL FACTS / DECEMBER 2026",
        " \x01 Facts checked 20 October 2026": " \x01 Facts checked 25 December 2026",
    }
    for idx, (args, op) in enumerate(content.operations):
        if op == b"Tj" and str(args[0]) in replacements:
            content.operations[idx] = ([ByteStringObject(replacements.pop(str(args[0])).encode("latin-1"))], b"Tj")
    if replacements:
        raise ValueError("Edition labels not found in the template")
    page.replace_contents(content)
    writer.add_metadata({"/Subject": SUMMARY, "/ModDate": "D:20261225",
                         "/Title": "Ahmadreza Samadi - Official facts, December 2026"})
    buffer = BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the reviewed December edition without writing")
    parser.add_argument("template", type=Path, nargs="?")
    parser.add_argument("output", type=Path, nargs="?")
    args = parser.parse_args()
    if args.check:
        output = args.output or Path(__file__).resolve().parents[1] / "assets/profile/ahmadreza-samadi-facts.pdf"
        actual = output.read_bytes()
        if sha256(actual).hexdigest() != PUBLISHED_SHA256:
            raise SystemExit("STALE published facts PDF differs from the reviewed edition")
        if args.template and build(args.template.read_bytes()) != actual:
            raise SystemExit("STALE facts PDF differs from the supplied source template")
        print("PASS published facts PDF matches the reviewed edition")
        raise SystemExit(0)
    if not args.template or not args.output:
        parser.error("Building requires both a template and an output")
    if args.template.resolve() == args.output.resolve():
        parser.error("Use a separate destination to preserve the template")
    result = build(args.template.read_bytes())
    if not args.output.exists() or args.output.read_bytes() != result:
        args.output.write_bytes(result)
