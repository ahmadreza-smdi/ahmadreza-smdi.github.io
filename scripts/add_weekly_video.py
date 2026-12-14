"""Add a verified public weekly video locally. The owner runs this manually."""
import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import urlsplit

from video_moments import (PLAYER, REGISTRY, caption_path, clips, seek_action,
                           sitemap_duration, weekly_captions)


ROOT = Path(__file__).resolve().parents[1]
SITE = "https://a-samadi.com"
TOPIC = "topics/tech-explained.html"


def schema(record):
    return '<script type="application/ld+json">\n' + json.dumps(
        record, ensure_ascii=False, indent=2
    ).replace("<", "\\u003c") + '\n</script>'


def render(template, record, lang, title, description, lines, links, hub, dimensions):
    fa = lang == "fa"
    path = urlsplit(record["mainEntityOfPage"]["@id"]).path
    url = SITE + path
    poster = record["thumbnailUrl"].removeprefix(SITE)
    mp4 = record["contentUrl"].removeprefix(SITE)
    style = '<link rel="stylesheet" href="/css/site.css">'
    if fa:
        style += '<link rel="stylesheet" href="/css/rtl.css">'
    if links:
        style += ''.join(
            f'<link rel="alternate" hreflang="{code}" href="{SITE}{target}">'
            for code, target in links.items()
        )
        style += f'<link rel="alternate" hreflang="x-default" href="{SITE}{links["en"]}">'
    labels = (
        ("خانه", "فناوری به زبان ساده", "متن ویدیو", "تماشا در یوتیوب", "مشاهده در لینکدین", "ویدیوی هفتگی")
        if fa else ("Home", "Tech explained", "Read the film transcript", "Watch on YouTube", "View on LinkedIn", "Weekly video")
    )
    home, topic, transcript, youtube, linkedin, eyebrow = labels
    main = {
        "@context": "https://schema.org", "@type": "WebPage",
        "@id": url + "#webpage", "url": url, "inLanguage": lang,
        "mainEntity": {"@id": record["@id"]}, "isPartOf": {"@id": SITE + "/#website"},
    }
    watch_style = re.search(r'<style>\.watch-film.*?</style>', template).group()
    player = (
        f'<div class="watch-film"><video data-watch-player controls playsinline preload="none" '
        f'poster="{poster}" width="{dimensions[0]}" height="{dimensions[1]}" aria-label="{escape(title)}">'
        f'<source src="{mp4}" type="video/mp4"><a href="{mp4}">{escape(title)}</a></video></div>'
    )
    link_markup = f'<a href="{escape(record["sameAs"])}">{youtube}</a>'
    link_markup += f' · <a href="{escape(record["subjectOf"]["url"])}">{linkedin}</a>'
    language_link = f'<p><a lang="en" href="{links["en"]}">English</a></p>' if fa else ''
    og = {
        "type": "video.other", "site_name": "Ahmadreza Samadi", "locale": "fa_IR" if fa else "en_US",
        "title": title, "description": description, "url": url, "image": SITE + poster,
    }
    head = ''.join(f'<meta property="og:{key}" content="{escape(value)}">' for key, value in og.items())
    return (
        f'<!doctype html>\n<html lang="{lang}"' + (' dir="rtl"' if fa else '') + '><head>\n'
        '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
        f'<title>{escape(title)}</title><meta name="description" content="{escape(description)}">'
        '<meta name="robots" content="index, follow, max-image-preview:large">'
        f'<link rel="canonical" href="{url}">{style}{watch_style}{head}'
        f'<meta name="twitter:card" content="summary_large_image">{schema(record)}{schema(main)}{PLAYER}</head><body class="editorial-body">'
        f'<a class="skip-link" href="#main">{home}</a><header class="editorial-header">'
        f'<a href="{"/fa/" if fa else "/"}"><img src="/assets/brand/ahmadreza-samadi-mark-azure.svg" alt="" width="44" height="28">Ahmadreza Samadi</a></header>'
        f'<main id="main" class="editorial"><nav class="byline" aria-label="{topic}"><a href="{hub}">{topic}</a></nav>'
        f'<p class="eyebrow">{eyebrow}</p><h1>{escape(title)}</h1><p class="lead">{escape(description)}</p>{player}'
        f'<p class="watch-note">{link_markup}</p>{language_link}'
        f'<details class="watch-transcript"><summary>{transcript}</summary>'
        + ''.join(f'<p>{escape(line)}</p>' for line in lines) + '</details></main></body></html>\n'
    )


def add(args):
    slug = args.folder.name
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError("Use a video folder with a lowercase hyphenated name")
    if (urlsplit(args.youtube).hostname not in {"youtube.com", "www.youtube.com", "youtu.be"}
            or urlsplit(args.linkedin).hostname != "www.linkedin.com"
            or any(urlsplit(url).scheme != "https" for url in (args.youtube, args.linkedin))):
        raise ValueError("Pass public HTTPS YouTube and LinkedIn post URLs")
    if args.description and not 10 <= len(args.description.split()) <= 30:
        raise ValueError("Use a 10–30 word English description for the site catalogue")
    if args.date > date.today():
        raise ValueError("Publication date is in the future")
    for title, description in [(args.title, args.description), (args.fa_title, args.fa_description)]:
        if title and (not 15 <= len(title) <= 60 or not 120 <= len(description) <= 165):
            raise ValueError("Use a 15–60 character title and a 120–165 character description")
    source = args.folder / args.video
    poster = args.folder / args.cover
    max_size = max(p.stat().st_size for p in (ROOT / "assets/writing").glob("*/film.mp4"))
    if source.stat().st_size > max_size:
        raise ValueError("Final MP4 exceeds the existing self-hosted film size range")
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height:format=duration", "-of", "json", str(source)
    ]))
    dimensions = probe["streams"][0]
    duration = probe["format"]["duration"].rstrip("0").rstrip(".")
    editions = {"en": (args.title, args.description, args.transcript)}
    if args.fa_title and args.fa_description:
        editions["fa"] = (args.fa_title, args.fa_description, args.fa_transcript or args.transcript)
    asset = ROOT / "assets/weekly" / slug
    urls = {lang: ("/fa" if lang == "fa" else "") + f"/watch/weekly-{slug}.html" for lang in editions}
    registry = ROOT / REGISTRY
    moments = json.loads(registry.read_text())
    selection = json.loads(args.chapters.read_text()) if args.chapters else []
    if not isinstance(selection, list):
        raise ValueError('Pass a JSON list of reviewed cue headings')
    timings = None
    pages = {}
    entries = []
    transcripts = {}
    template = (ROOT / "watch/cookie-consent.html").read_text()
    for lang, (title, description, transcript) in editions.items():
        lines, times = weekly_captions(caption_path(args.folder, transcript), lang)
        if timings is not None and timings != times:
            raise ValueError('English and Persian timestamps differ')
        timings = times
        if not lines or any(not line.strip() for line in lines):
            raise ValueError(f"Missing {lang} transcript")
        transcripts[lang] = lines
        url = SITE + urls[lang]
        record = {
            "@context": "https://schema.org", "@type": "VideoObject", "@id": url + "#video",
            "name": title, "description": description, "uploadDate": args.date.isoformat(),
            "duration": "PT" + duration + "S", "thumbnailUrl": f"{SITE}/assets/weekly/{slug}/cover.jpg",
            "contentUrl": f"{SITE}/assets/weekly/{slug}/film.mp4", "inLanguage": "en",
            "creator": {"@id": SITE + "/#person"}, "mainEntityOfPage": {"@id": url + "#webpage"},
            "sameAs": args.youtube, "subjectOf": {"@type": "SocialMediaPosting", "url": args.linkedin},
            "transcript": " ".join(lines),
        }
        record["potentialAction"] = seek_action(url)
        if times:
            if not selection:
                raise ValueError('Timestamped captions require --chapters with reviewed cue numbers and names')
            record["hasPart"] = clips(url, lang, record["duration"], times, selection)
        elif selection:
            raise ValueError('Cannot apply chapter headings without timestamped captions')
        hub = "/" + (("fa/" if lang == "fa" else "") + TOPIC)
        pages[lang] = render(template, record, lang, title, description, lines,
                             urls if len(urls) > 1 else {}, hub, (dimensions["width"], dimensions["height"]))
        entry = f'    <url>\n        <loc>{url}</loc>\n'
        entry += '        <video:video>\n'
        for tag, key in (("thumbnail_loc", "thumbnailUrl"), ("title", "name"), ("description", "description"),
                         ("content_loc", "contentUrl"), ("publication_date", "uploadDate")):
            entry += f'            <video:{tag}>{escape(record[key])}</video:{tag}>\n'
        entry += f'            <video:duration>{sitemap_duration(record["duration"])}</video:duration>\n'
        entries.append(entry + '        </video:video>\n    </url>\n')
    sitemap = ROOT / "sitemap.xml"
    xml = sitemap.read_text()
    if any(url in xml for url in urls.values()) or asset.exists():
        raise ValueError("This weekly video already has site assets or a sitemap entry")
    if 'weekly-' + slug in moments or any((ROOT / url.lstrip('/')).exists() for url in urls.values()):
        raise ValueError("This film already has chapter evidence or a watch page")
    moments['weekly-' + slug] = ({"headings": selection, "times": timings} if timings
                                 else {"reason": "No timestamped captions"})
    asset.mkdir(parents=True)
    shutil.copyfile(source, asset / "film.mp4")
    shutil.copyfile(poster, asset / "cover.jpg")
    (asset / "transcripts.json").write_text(json.dumps(transcripts, ensure_ascii=False, indent=2) + "\n")
    for lang, page in pages.items():
        target = ROOT / urls[lang].lstrip("/")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page)
    sitemap.write_text(xml.replace("</urlset>", "".join(entries) + "</urlset>"))
    registry.write_text(json.dumps(moments, ensure_ascii=False, indent=2) + "\n")
    index = ROOT / "locales/weekly-videos.json"
    items = json.loads(index.read_text()) if index.exists() else {}
    items[slug] = {lang: {"path": urls[lang], "title": title, "description": desc}
                   for lang, (title, desc, _) in editions.items()}
    index.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    for name in ("youtube", "linkedin", "title", "description", "video", "cover", "transcript"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--chapters", type=Path, help="Reviewed JSON list of cue (one-based), en and optionally fa headings")
    parser.add_argument("--date", required=True, type=date.fromisoformat)
    for name in ("fa-title", "fa-description", "fa-transcript"):
        parser.add_argument("--" + name)
    parser.add_argument("--defer-checks", action="store_true", help="Add several films before rebuilding and checking")
    args = parser.parse_args()
    if bool(args.fa_title) != bool(args.fa_description):
        parser.error("Provide both Persian title and description together")
    add(args)
    if not args.defer_checks:
        for script in ("build_topic_hubs", "build_analytics", "enrich_metadata", "build_answer_resources",
                       "build_llms", "build_ask_index"):
            subprocess.run([sys.executable, f"scripts/{script}.py"], cwd=ROOT, check=True)
        subprocess.run([sys.executable, "scripts/build_film_css.py", "--add-current"], cwd=ROOT, check=True)
        new_paths = [str(path.relative_to(ROOT)) for path in (ROOT / "assets/weekly" / args.folder.name).glob("*")]
        new_paths.extend(str(path.relative_to(ROOT)) for directory in ("watch", "fa/watch")
                         for path in (ROOT / directory).glob(f"weekly-{args.folder.name}.html"))
        subprocess.run(["git", "add", "--intent-to-add", "--", *new_paths], cwd=ROOT, check=True)
        subprocess.run([sys.executable, "scripts/check_all.py"], cwd=ROOT, check=True)
    print("After reviewing the diff and checks, commit, pull --ff-only, and push main.")
    print("Then run python3 scripts/publish.py --dry-run and python3 scripts/publish.py.")
    print("Run the printed Pages build command, then python3 scripts/check_all.py --live.")


if __name__ == "__main__":
    main()
