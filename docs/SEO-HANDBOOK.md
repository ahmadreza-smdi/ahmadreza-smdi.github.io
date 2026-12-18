# How this website reaches search and AI readers

The public identity begins with a Dubai technology entrepreneur who builds AI and runs a business. Appraiva and Royal Abraj supply the two concrete roles. Edit the identity source in `locales/brand-layer.json` and run its generators. The visible biography, the Person description and the first-person summary in the two machine catalogues have different audiences. Use the approved brand foundation and retain the company facts.

The sitemap lists indexable pages. Each translated family points to its own canonical editions and to the English default. Persian and Arabic have their own entry URLs. Article navigation draws on the reviewed topic and related-link configuration. Studies, tools, films and articles can describe property in their own terms.

## Verify a change

Run `python3 scripts/check_all.py`. The manual runner discovers each local checker, generator check and fixture. A generator check reports stale output. The brand checks protect names, roles, evidence boundaries, identity order, links and the metadata comparison. The link and locale checks validate destinations, fragments, alternate groups, local click depth, text direction and Persian characters. All regular images need positive width and height. The initial first-party byte budget counts local HTML, CSS and its referenced assets, scripts, fonts, eager images and posters. The data explorer has its own measured allowance. The budget is an offline regression check. Browser timing and accessibility still need a browser measurement.

Film, study, source, date and build checks protect structured data and public evidence. The publish-tree builder combines sitemaps, public links, dependencies and reviewed compatibility paths. The private measurement exports and this handbook stay outside the website tree. Previously published compatibility files remain on the site branch until the owner decides their disposition.

### Prepare a bilingual study by hand

Before committing, use `python3 scripts/check_all.py --study-receipt /path/to/Study-Prepared.json` only for a new English and Persian study with matching directory names under `studies/` and `fa/studies/`. Stage and review both index pages. Keep the preparation record outside the checkout. It identifies `kind` as `manual-study`, `status` as `prepared-locally-not-published`, the directory name as `slug`, and the current full commit as `baseHead`. The `ownedHashes` object maps exactly those two relative HTML paths to SHA-256 digests of the reviewed bytes. Set `automatic_daily_exception`, `committed`, `pushed` and `liveVerified` to false.

The title checker requires the matching new pair, checks both canonicals and the 60-character limit, and checks changed existing pages too. It rejects mixed batches. Continue to use the existing daily receipt for daily articles. A preparation record conveys no release permission, human review or automatic exception.

## Publish or restore

1. Run the full local suite. Review the changed files and commit only the intended work. Pull with `git pull --ff-only` and push the source branch `main`.
2. Run `python3 scripts/publish.py --dry-run`. Compare the public path set and byte changes with the intended release.
3. Run `python3 scripts/publish.py`, review its printed command and execute that command. Pages serves the repository’s `site` branch at the root.
4. Run `python3 scripts/check_all.py --live` and check the cache-busted changed URLs. If a release breaks a public URL, restore the last tree first with `python3 scripts/publish.py --rollback` and its printed command. Verify the restored site before repairing and republishing.

## November measurement

Through 8 December 2026 the search-result text, visible copy, titles, headings, URLs, bios, topic assignments, breadcrumbs, artwork and layout are frozen. Preserve the baseline so the pre/post Search Console comparison remains interpretable. Record visible editorial proposals privately for the owner after the window. The owner repeats the assistant test on 1 February 2027.

**In-app accessibility check (manual, offline).** Use the local `axe.min.js` from axe-core 4.10.3; the checker verifies the pinned file hash. Run `python3 scripts/check_axe_iab.py --serve-local /path/to/axe.min.js`, open its loopback URL in the in-app browser, click **Run the template checks**, and save the receipt outside the repo. Stop the temporary server. Run `WEBSITE_AXE_RECEIPT=/private/axe-iab-receipt.json python3 scripts/check_all.py`. A changed site input or missing sample invalidates the receipt. Without a receipt the check reports SKIP. Review incomplete rules and keyboard behaviour separately.

## AI answers

Run `python3 scripts/build_answer_resources.py` and `python3 scripts/build_llms.py` after editing a reviewed source page. The manual release checks discover the following checks and failing fixtures automatically.

- Catalogue text and public passages must reproduce from the published HTML.
- Thirty main-content Markdown companions must match their HTML and each must have one head discovery link. The three biographies, three Royal Abraj case pages and the founder essay omit operator material outside the approved public scope.
- Typed declarations of the owner must share one Person ID, identifying description and named portrait. Bare ID references resolve to that entity.
- Sitemap modification times cannot follow the latest Git commit for the associated page. The reviewed page revisions identify meaningful source changes independently of the build clock. Editorial publication and film upload dates retain their original meanings.
- Raw HTML must retain the previously measured identity facts for each template and language. Utility and verification endpoints have different content requirements.
- The repository's 19 declared crawler-policy expectations and content signals are checked offline. The served edge policy needs a separate live comparison.

The Markdown companions are outside the sitemap. GitHub Pages serves static files from the site branch with Jekyll disabled. A Markdown body cannot set an HTTP robots header. Treat the HTML URL as canonical in discovery and review any HTTP header policy separately.


### Machine readability checks

Run `python3 scripts/check_readiness.py` through the usual offline suite. The six regression fixtures run with `python3 scripts/test_readiness.py`.

- Structured facts and visible supporting passages have per-page review fingerprints. Recheck attribution and linked evidence before changing the corresponding fixture. Revision timestamps also have a dedicated Git check.
- Hidden and decorative content, CSS, comments and media labels are compared with the reviewed conditional controls and checked for assistant-directed copy.
- Each visitor page has one main landmark. Editorial articles have an article body, and the author and related navigation belong in complementary landmarks.
- Interactive tool inputs require accessible names, and updating results require announcements and valid output descriptions.
- Markdown excerpts exclude repeated author, follow and related modules. The full catalogue check also rebuilds the complete output from its sources.
- Film transcripts must equal the published watch transcript or subtitle cue text, and caption links must resolve to the corresponding player track.

## Offline checks for published pages

- `check_watch_pages.py` matches transcript text, reviewed chapter cues, timestamp links and video sitemap fields against each watch page.
- `check_editorial_policy.py` rejects noindex URLs in the sitemap and noindex directives on protected pages.
- Canonicals must resolve directly to an indexable, self-canonical file in the sitemap. The live check verifies HTTP 200 and matching content on directory URLs too.
- Topic hubs must reproduce the visible link names, order and destinations in a single CollectionPage ItemList.
- Persian body copy, metadata and labels use Persian yeh and kaf outside the approved Arabic name or Arabic passages.
- For sourced edits, read each new claim against its visible citation before updating the prose and passage hashes in `scripts/fixtures/reviewed-sources.json`. The guard detects changes and separated references.
- `check_template_budgets.py` checks estimated initial bytes against a limit for each template, including the explorer data.
- Repeat five in-app runs per affected sample after code, style or sampled HTML changes. Update `scripts/fixtures/template-budgets.json` with reviewed fingerprints and measured longest tasks of at most 300 ms per run.

### Published change history

Run `python3 scripts/changes_since.py --since 2026-11-09 --until 2026-12-15` with current local `origin/site` history. Keep its CSV output outside the repository. Both dates include the full Tehran day. Each public URL has one row per affected day. The events column preserves each individual publication, reversal and shared stylesheet or script dependency. The January and February columns use the public file locks. A branch timestamp records publication to Git, not the instant a cache refreshed.

## Release coverage

Run `python3 scripts/check_coverage.py` and `python3 scripts/test_coverage.py` locally or use the complete check suite.

- Breadcrumbs must follow the displayed route, resolve to published HTML and have consecutive positions, with unchanged held omissions deferred.
- Each translated family must link to itself, every canonical sibling and its English default. The separate live check verifies actual HTTP 200 responses.
- Person and employer identifiers must agree with the reviewed graph, including Appraiva before Royal Abraj Group.
- Every sitemap page must have its exact public Markdown transcription, including source dates and roles where supplied. Regenerate the mirrors, Ask directory and both catalogues together.
- A dateModified change after the December source audit requires an actual main-content edit in the same revision. Changing only a timestamp or the head fails.
- Hold each recorded blob until its Tehran release day. A proven factual correction requires the path, old and corrected hashes, date, public source and corrected fact in `scripts/fixtures/factual-corrections.json`.

See [the weekly video routine](WEEKLY-VIDEO.md) for caption inputs, local checks and publication.
