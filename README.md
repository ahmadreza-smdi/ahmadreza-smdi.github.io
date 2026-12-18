# Ahmadreza Samadi

**I build AI products around real business problems.**

I’m a technology entrepreneur based in Dubai. I work remotely as Co-Founder & Technical Lead of Appraiva, based in Cleveland, Ohio. I’m also Co-Founder & CEO of Royal Abraj Group in Dubai.

This repository contains the source for [my personal website](https://a-samadi.com/). [Biography and official profiles](https://a-samadi.com/about.html) · [Press kit](https://a-samadi.com/press.html)

## Which amount should go on the expense claim?

Two signed copies of one receipt show different amounts. Both are under the spending limit. A person reviewing the claim still needs to know which copy to trust. Can the assistant leave the amount blank and flag the disagreement?

In [my study of conflicting documents](https://a-samadi.com/studies/ai-document-conflicts/), three models faced 48 short fictional English conflicts. Ordinary requests produced 81 clear warnings in 144 replies. A three-step request produced 135 in 144. It also gave the models permission to stop. The test used one provider and AI judges, with no human review. Neither company participated.

- [Try ten fictional cases](https://a-samadi.com/tools/ai-document-test/) before looking at the answers.
- [Inspect the public replies and calculations](https://a-samadi.com/studies/ai-document-conflicts/rebuild.zip). The archive gives individual replies for 60 public cases, including controls. It uses totals for 20 private cases.
- [Estimate the cost per accepted result](https://a-samadi.com/tools/ai-agent-cost-calculator/). Include every attempt and the time spent checking the work, even when you reject it.

## Explore the work

- [Appraiva: turning property imagery into decision support](https://a-samadi.com/work/appraiva.html) — my work on AI real estate intelligence as Co-Founder & Technical Lead.
- [Royal Abraj Group: digital strategy and technology](https://a-samadi.com/work/royal-abraj.html) — Co-Founder & CEO of the Dubai group covering property brokerage and documents-clearing services.
- [Oxfam Novib: a data foundation for CRM and analytics](https://a-samadi.com/work/oxfam-novib.html) — Azure data infrastructure for CRM migration and analytics.

These pages describe my professional roles and background; this repository contains the personal website source.

## Read and try

- [Before You Build the AI](https://a-samadi.com/tools/before-you-build-ai.html) — an interactive field guide for defining a decision, reviewing its evidence and planning a first experiment. The worksheet runs in the browser and supports text export and printing.
- [English writing](https://a-samadi.com/writing/) — essays on AI products, data and PropTech.
- [English RSS feed](https://a-samadi.com/writing/feed.xml) — article summaries linking to the original essays.
- [Biography and official profiles](https://a-samadi.com/about.html) · [Get in touch](https://a-samadi.com/#contact).

## Try the property-research example

![Property-decision guide preview in the existing Lagoon design](assets/share/avm-vs-appraisal.png)

Open the [live English guide](https://a-samadi.com/tools/before-you-build-ai.html) with JavaScript enabled. **Property research** loads automatically and builds an illustrative brief. You can reload it with the **Property research** button; **Support triage** loads another example, and **Start empty** clears the worksheet.

The property example asks which properties deserve closer investigation before an investor commits more time. Its next action is a shortlist followed by requests for missing information or a manual inspection. The initial selections are:

- Evidence: **Some is available; gaps remain**.
- Consequences: **It creates meaningful rework or cost**.
- Review: **A person reviews every result**.

The default **Resolve first** section begins:

> Make the gaps visible. Identify missing sources and define when the tool must ask for information or hand the decision back to a person.

Try changing **Who reviews before action?** to **No review is planned**. Both **Export .txt** and **Print / save PDF** become disabled when an input changes. Click **Build my decision brief** to rebuild from the completed fields; the brief now recommends adding a review step, and export/print become available again.

Export before leaving: worksheet entries stay in page memory. This is a structured thinking aid with illustrative scenarios, not customer results or a validated assessment. The [worksheet logic](js/decision-guide.js) turns the selected evidence, consequences and review choices into guidance; it does not validate the supplied evidence.

Inspect the [English page source](tools/before-you-build-ai.html) alongside the worksheet logic.

## Offline video publication-date linter

[Video date lint](tools/video-date-lint/) is an original Python utility for checking local HTML JSON-LD and video sitemap publication dates. It reports missing timezones, impossible dates and conflicting timestamps for the same exact video URL without modifying files or making network requests.

From the repository root, with Python 3.10 or newer:

```sh
python3 tools/video-date-lint/video_datetime_lint.py . --sitemap sitemap.xml --strict-datetime --require-sitemap-dates --require-video
```

The [utility documentation](tools/video-date-lint/README.md) explains the checks, exit codes, tests and limits. Its [MIT license](tools/video-date-lint/LICENSE) covers only files within `tools/video-date-lint/`; it does not relicense the rest of this repository or its media and fonts.

## Preview locally

The site uses static HTML, CSS and JavaScript. From the repository root, start a local server with Python 3:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [localhost:8000](http://localhost:8000/). No build step is required to preview the checked-in site.

The interface uses its own system, Lagoon: a pale mist canvas, deep sea-ink type, pastel mint and sky for surfaces and light, and one lagoon teal for links and actions. Quiet land contours (`assets/img/contours.svg`) sit behind the homepage hero and the top of each reading page, a nod to property and land data. Sora sets names, headings and controls; running Latin text uses the reader's system font; Persian and Arabic text uses Vazirmatn. The web fonts are self-hosted in `assets/fonts/` under the SIL Open Font License (`assets/fonts/OFL.txt`).

`js/future.js` adds the homepage behavior: the Dubai clock, the Ask panel (⌘K / Ctrl K, `/` or any Ask button) that searches the page and streams back the best passage, the portrait frame (a scan passes over it when the page opens and when the pointer arrives, and it leans toward the pointer), the living terrain behind the hero (a canvas of shifting contour lines with data points flowing along them, a rise under the pointer, a ripple from the portrait scan and from taps on touch screens; it falls back to the static contours), pointer light on cards and the name, section names that resolve from scrambled characters, the floating Ask button, and the Appraiva console run. All pages use cross-document view transitions, and section survey lines draw with scroll where the browser supports scroll-driven animation. Every effect follows the page's pause control, stops when its part of the page is off screen or the tab is hidden, and honors reduced-motion preferences; without JavaScript the page is complete and static. Reading pages share the same tokens through CSS only.

## Maintain the source

Run these existing checks from the repository root with Python 3 and Node.js:

```sh
python3 scripts/check_locale_parity.py
python3 scripts/check_internal_links.py
node scripts/check_guide_locales.mjs
python3 scripts/build_feed.py --check
python3 scripts/enrich_metadata.py --check
python3 scripts/build_llms.py --check
```

The checks cover language and canonical metadata, author identity, same-site page and fragment links, localized guide behavior and exports, RSS consistency, and the social and search metadata every page carries in its own language.

| When changing | Source and regeneration command |
| --- | --- |
| Shared styles | Edit `css/premium.css`, `css/editorial.css` and `css/refinement.css`; run `python3 scripts/build_styles.py`. |
| Homepages | Edit `index.html` and translations in `locales/fa.json` and `locales/ar.json`; run `python3 scripts/build_locales.py`. |
| Interactive guide | Edit the English guide and `js/decision-guide.js`, plus `locales/decision-guide-fa.json` and `locales/decision-guide-ar.json`; run `python3 scripts/build_guide_locales.py`. |
| Page metadata and sitemap languages | Run `python3 scripts/enrich_metadata.py` after adding or translating a page. It fills in missing Open Graph, Twitter and robots tags in the page's language, the sitemap's hreflang links and the structured-data links that mark English pages as the originals (`workTranslation`) and Persian and Arabic pages as their translations (`translationOfWork`); then regenerate the homepages and guide. |
| AI assistant map | Run `python3 scripts/build_llms.py` after adding or retitling pages. It rewrites `llms.txt` from the sitemap and each page's title and description, English first. |
| English writing feed | Edit the articles' metadata; run `python3 scripts/build_feed.py`. Keep original publication dates and include the existing RSS discovery link in new English articles. |
| Rent study translations | Edit the English study and `locales/rent-study.json`; run `python3 scripts/enrich_study_metadata.py`, then `python3 scripts/build_rent_study_locales.py`. Check both with `--check`, plus `node scripts/test_rent_study_locales.mjs`. Keep the original model and data shared across languages. |

Review generated changes and run the checks before publishing. Keep English as the primary entry point, preserve Persian and Arabic URLs, and retain the site's motion controls and reduced-motion support.

## How to cite

By [Ahmadreza Samadi](https://a-samadi.com/about.html). Cite a particular page by its title, author, canonical URL, published/modified date and access date. For this source repository, include the exact commit permalink; individual studies and utilities retain their own citation metadata.

## Rights

See [LICENSE](LICENSE). No blanket licence is assigned to the original website, profile text, selected photographs or AS mark. Existing third-party and explicitly licensed utility files retain their own terms.

![Public valuation-range checker with an explicitly fictional example](docs/valuation-range-preview.png)

The tool describes entered estimates; it does not verify a property value. [Open the valuation range checker](https://a-samadi.com/tools/valuation-range.html).

## Before you push

Run `python3 scripts/check_all.py` before committing and pushing a reviewed change to `main`. The checks use Python, Node and a PDF text reader. Review every failure and every changed search-metadata fingerprint. The manual Pages publisher copies reached pages, their assets, discovery files and the previously served files listed in `publish-extra.json`.

The public root `/.gitattributes` is pinned to its reviewed 40 bytes. Every other `.git*` path is excluded. For the initial branch migration, use `--initial-live-tree VERIFIED_TREE_ID` with the tree ID verified against the live inventory. That first commit uses the currently deployed blobs for the reviewed paths.

Publishing a reviewed, pushed `main` commit takes two commands.

1. Run `python3 scripts/publish.py`. It builds the tree and pushes its commit to `site` by fast-forward. The first commit has no parent.
2. Run the single shell command printed by the publisher. It sets the native Pages source to `site`, requests a build, waits for the exact commit and restores workflow mode on exit. Check the public delivery with `python3 scripts/check_all.py --live`.

Run `python3 scripts/publish.py --dry-run` to verify the reviewed public tree without pushing. To roll back one release, run `python3 scripts/publish.py --rollback`, then run its printed build command. The rollback adds a fast-forward commit containing the previous public tree. If the deployment machine loses power, restore Pages mode with `gh api -X PUT repos/ahmadreza-smdi/ahmadreza-smdi.github.io/pages -f build_type=workflow` and verify the build status before retrying.

For a local preview, run `python3 scripts/build_publish_tree.py --output /path/to/new-preview` with a new directory outside this checkout. Existing public scripts, locales and receipts stay in the tree by default. Withdrawal requires an owner decision.

### Positioning and page-quality checks

- `scripts/check_brand.py` checks the lead idea in the owner's Person data and machine catalogues. Property studies and company-specific descriptions retain their own subjects.
- `scripts/check_page_quality.py` checks orphan pages, three-click reachability from each language homepage and links to redirect stubs.
- The same check verifies alternate targets, language and direction, and Persian yeh and kaf while preserving the quoted Arabic name.
- It also checks positive image dimensions and a 512 KiB initial first-party budget, with 1,792 KiB for the interactive data explorer.
- For a real offline WCAG A/AA scan, run the in-app template check in the handbook, then set `WEBSITE_AXE_RECEIPT` when running `scripts/check_all.py`. Missing receipts are skipped; stale or failing receipts fail.
- `scripts/test_page_quality.py` exercises failing fixtures for each guardrail. The manual runner discovers both scripts. The source repository includes the handbook at `docs/SEO-HANDBOOK.md`.

### Add a published weekly video

Follow the [weekly video guide](https://github.com/ahmadreza-smdi/ahmadreza-smdi.github.io/blob/main/docs/WEEKLY-VIDEO.md) or run `python3 scripts/add_weekly_video.py --help`.
Provide the published YouTube link, actual publication date, final MP4 and cover, English and Persian titles, descriptions and timed captions. LinkedIn is optional. Captions supply chapter names unless you provide reviewed cue selections.
The command needs ffprobe, Python and the dependencies in `scripts/requirements-film-css.txt`.
It generates the watch pages, updates discovery, runs local checks and prints the manual publishing steps.
Review and commit the result before using the documented Pages publisher.
