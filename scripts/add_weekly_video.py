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
import tempfile
from urllib.parse import parse_qs, urlsplit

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
    if fa and hub.endswith("business-systems-dubai.html"):
        topic = "هوش مصنوعی و سامانه‌های کسب‌وکار"
    about = ('<a href="/fa/about.html">دربارهٔ احمدرضا صمدی</a>' if fa
             else '<a href="/about.html">About Ahmadreza Samadi</a>')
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
    if record.get('subjectOf'):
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
        + ''.join(f'<p>{escape(line)}</p>' for line in lines) + f'</details><footer class="editorial-footer">{about}</footer></main></body></html>\n'
    )


def validate_publication(youtube, posted, linkedin=None):
    """Validate supplied evidence locally. Never visit a platform or infer a publication."""
    if not posted or posted > date.today():
        raise ValueError("Supply the actual, non-future publication date")
    for value in (youtube, linkedin) if linkedin is not None else (youtube,):
        if not value or re.search(r"[\s\\]", value):
            raise ValueError("Pass a public HTTPS post URL")
        u = urlsplit(value)
        if u.scheme != "https" or u.netloc != u.hostname:
            raise ValueError("Use public HTTPS links without user information or ports")
    u = urlsplit(youtube)
    video_id = ""
    if u.hostname == "youtu.be":
        video_id = u.path.removeprefix("/")
    elif u.hostname in ("youtube.com", "www.youtube.com", "m.youtube.com"):
        if u.path == "/watch":
            video_id, = parse_qs(u.query).get("v", [""])
        elif u.path.startswith("/shorts/"):
            video_id = u.path.removeprefix("/shorts/").removesuffix("/")
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValueError("Use the URL of the public YouTube video or Short")
    if linkedin:
        u = urlsplit(linkedin)
        if u.hostname != "www.linkedin.com" or not re.fullmatch(
                r"/(?:posts/[a-zA-Z0-9_%.-]+|feed/update/urn:li:activity:[0-9]+)/?", u.path):
            raise ValueError("Supply a public LinkedIn post or omit --linkedin")


def weekly_hub(lang, today):
    from site_structure import LOCKS
    normal = ("fa/" if lang == "fa" else "") + TOPIC
    if normal not in LOCKS or today.isoformat() >= LOCKS[normal]["until"]:
        return normal
    alternative = "fa/topics/business-systems-dubai.html"
    if lang != "fa" or alternative in LOCKS:
        raise ValueError("A weekly hub would overwrite a held page")
    return alternative


def cue_headings(captions):
    """Use complete existing cue text in each language, without guessing chapter words."""
    n = len(captions["en"])
    if n < 2 or len(captions["fa"]) != n:
        raise ValueError("Provide matching timed caption tracks with at least two cues")
    return [dict(cue=i + 1, en=captions["en"][i], fa=captions["fa"][i])
            for i in (n * k // min(4, n) for k in range(min(4, n)))]


def add(args):
    slug = args.folder.name
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError("Use a video folder with a lowercase hyphenated name")
    validate_publication(args.youtube, args.date, args.linkedin)
    if not 10 <= len(args.description.split()) <= 30:
        raise ValueError("Use a 10–30 word English description for the site catalogue")
    for title, description in [(args.title, args.description), (args.fa_title, args.fa_description)]:
        if not 15 <= len(title.strip()) <= 60 or not 120 <= len(description.strip()) <= 165:
            raise ValueError("Use a 15–60 character title and a 120–165 character description")
    # Fail before copying media if a previous release already has this preview.
    from answer_resources import PAGES
    from seo_document import Document
    titles = {args.title.strip(), args.fa_title.strip()}
    summaries = {args.description.strip(), args.fa_description.strip()}
    if len(titles) != 2 or len(summaries) != 2:
        raise ValueError("Use distinct English and Persian titles and descriptions")
    for page in PAGES:
        doc = Document((ROOT / page).read_text()).snapshot(page)
        if doc["title"] in titles or doc["description"] in summaries:
            raise ValueError("Weekly title or description already in use on " + page)
    source = caption_path(args.folder, args.video)
    poster = caption_path(args.folder, args.cover)
    if source.suffix.lower() != ".mp4" or poster.suffix.lower() not in (".jpg", ".jpeg"):
        raise ValueError("Supply the final MP4 and JPEG cover")
    if args.transcript.endswith(".srt") and not args.fa_transcript:
        raise ValueError("A separate Persian SRT is required with English SRT")
    max_size = max(p.stat().st_size for p in (ROOT / "assets/writing").glob("*/film.mp4"))
    if source.stat().st_size > max_size:
        raise ValueError("Final MP4 exceeds the existing self-hosted film size range")
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height:format=duration", "-of", "json", str(source)
    ]))
    dimensions = probe["streams"][0]
    duration = probe["format"]["duration"].rstrip("0").rstrip(".")
    editions = {
        "en": (args.title, args.description, args.transcript),
        "fa": (args.fa_title, args.fa_description, args.fa_transcript or args.transcript),
    }
    asset = ROOT / "assets/weekly" / slug
    urls = {lang: ("/fa" if lang == "fa" else "") + f"/watch/weekly-{slug}.html" for lang in editions}
    registry = ROOT / REGISTRY
    moments = json.loads(registry.read_text())
    selection = json.loads(args.chapters.read_text()) if args.chapters else []
    if not isinstance(selection, list):
        raise ValueError('Pass a JSON list of reviewed cue headings')
    tracks = {}
    timings = None
    for lang, (_, _, transcript) in editions.items():
        lines, times = weekly_captions(caption_path(args.folder, transcript), lang)
        if not times or not lines or any(not line.strip() for line in lines):
            raise ValueError("Use timed English and Persian cues, not social descriptions")
        if timings is not None and timings != times:
            raise ValueError("English and Persian timestamps differ")
        tracks[lang], timings = lines, times
    if not args.chapters:
        selection = cue_headings(tracks)
    if len(selection) < 2:
        raise ValueError("Select at least two chapter cues")
    hubs = {lang: weekly_hub(lang, date.today()) for lang in editions}
    pages = {}
    entries = []
    transcripts = {}
    template = (ROOT / "watch/cookie-consent.html").read_text()
    for lang, (title, description, transcript) in editions.items():
        lines, times = tracks[lang], timings
        transcripts[lang] = lines
        url = SITE + urls[lang]
        record = {
            "@context": "https://schema.org", "@type": "VideoObject", "@id": url + "#video",
            "name": title, "description": description, "uploadDate": args.date.isoformat(),
            "duration": "PT" + duration + "S", "thumbnailUrl": f"{SITE}/assets/weekly/{slug}/cover.jpg",
            "contentUrl": f"{SITE}/assets/weekly/{slug}/film.mp4", "inLanguage": "en",
            "creator": {"@id": SITE + "/#person"}, "mainEntityOfPage": {"@id": url + "#webpage"},
            "sameAs": args.youtube,
            "transcript": " ".join(lines),
        }
        record["potentialAction"] = seek_action(url)
        if args.linkedin:
            record["subjectOf"] = {"@type": "SocialMediaPosting", "url": args.linkedin}
        record["hasPart"] = clips(url, lang, record["duration"], times, selection)
        hub = "/" + hubs[lang]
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
    if any((ROOT / path.lstrip("/")).with_suffix(".md").exists() for path in urls.values()):
        raise ValueError("A corresponding Markdown file already exists")
    moments['weekly-' + slug] = {"headings": selection, "times": timings}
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
    items[slug] = {lang: {"path": urls[lang], "title": title, "description": desc, "hub": hubs[lang]}
                   for lang, (title, desc, _) in editions.items()}
    index.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--linkedin", help="Optional public LinkedIn post")
    parser.add_argument("--video", default="film.mp4")
    parser.add_argument("--cover", default="cover.jpg")
    parser.add_argument("--transcript", default="build/cues.json")
    for name in ("youtube", "title", "description", "fa-title", "fa-description"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--chapters", type=Path, help="Reviewed JSON list of cue (one-based), en and fa headings")
    parser.add_argument("--date", required=True, type=date.fromisoformat)
    parser.add_argument("--fa-transcript")
    parser.add_argument("--defer-checks", action="store_true", help="Add several films before rebuilding and checking")
    args = parser.parse_args()
    add(args)
    if not args.defer_checks:
        with tempfile.TemporaryDirectory(prefix="weekly-hub-") as backup:
            subprocess.run([sys.executable, "scripts/build_topic_hubs.py", "--backup-root", backup],
                           cwd=ROOT, check=True)
        for script in ("build_analytics", "enrich_metadata", "build_answer_resources",
                       "build_llms", "build_ask_index"):
            subprocess.run([sys.executable, f"scripts/{script}.py"], cwd=ROOT, check=True)
        subprocess.run([sys.executable, "scripts/build_film_css.py", "--add-current"], cwd=ROOT, check=True)
        new_paths = [str(path.relative_to(ROOT)) for path in (ROOT / "assets/weekly" / args.folder.name).glob("*")]
        new_paths.extend(str(path.relative_to(ROOT)) for directory in ("watch", "fa/watch")
                         for path in (ROOT / directory).glob(f"weekly-{args.folder.name}.html"))
        new_paths.extend(str(Path(p).with_suffix(".md")) for p in list(new_paths) if p.endswith(".html"))
        subprocess.run(["git", "add", "--intent-to-add", "--", *new_paths], cwd=ROOT, check=True)
        subprocess.run([sys.executable, "scripts/check_all.py"], cwd=ROOT, check=True)
    print("After reviewing the diff and checks, commit, pull --ff-only, and push main.")
    print("Then run python3 scripts/publish.py --dry-run and python3 scripts/publish.py.")
    print("Run the printed Pages build command, then python3 scripts/check_all.py --live.")


if __name__ == "__main__":
    main()
