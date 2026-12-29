---
canonical: "https://a-samadi.com/studies/ai-property-id-search/"
language: "en"
title: "Can AI search miss the same property ID? | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/studies/ai-property-id-search/#page", "dateModified": "2026-12-30T03:08:00+03:30"}]
---

Business AI tests · Property search

# Can AI search miss the same property ID?

In a text search of 900 fictional listings, changing 357 to ٣٥٧ in an Arabic request for a roof photo moved the right listing from first to 762nd. Few listings fell that far.

[What changed?](https://a-samadi.com/studies/ai-property-id-search/#example) [Review workload](https://a-samadi.com/studies/ai-property-id-search/#workload) [When to stop](https://a-samadi.com/studies/ai-property-id-search/#lookup) [False matches](https://a-samadi.com/studies/ai-property-id-search/#false-matches) [Try the test](https://a-samadi.com/studies/ai-property-id-search/#review) [Check the cover photo](https://a-samadi.com/studies/ai-property-id-search/#covers) [Method](https://a-samadi.com/studies/ai-property-id-search/#method) [Data and code](https://a-samadi.com/studies/ai-property-id-search/#data)

[Ahmadreza Samadi](https://a-samadi.com/about.html) · AI-assisted analysis and writing

Same number, same catalogue

Arabic roof search · 900 listings

| Digits typed | First ID | Rank of 357 |
| --- | --- | --- |
| 357 | 357 | 1 |
| ٣٥٧ | 358 | 762 |

What if the catalogue uses ٣٥٧ too?

See the third result

The right listing reached second place. Listing ٣٥٦ still came first. The reviewer could now see both.

## How many correct listings disappeared?

Compare “العقار 357 · صورة السطح” with “العقار ٣٥٧ · صورة السطح”. The correct catalogue entry stays “الإعلان 357”.

In Ahmadreza Samadi’s Arabic test, writing the same property numbers with Arabic-Indic digits moved 399 of 900 correct listings out of the top ten. None entered. The catalogue kept Western digits throughout. Count both the [listings that left the top ten and those that entered](https://a-samadi.com/studies/ai-property-id-search/from_ascii_10.csv) when the digits changed.

After inspecting the results I tried a wider list. With Arabic-Indic digits, even 100 results included the target in only 542 cases. Ten results with Western digits covered 554. Compare [six list sizes](https://a-samadi.com/studies/ai-property-id-search/depths.csv) with the same catalogue.

Property 357 was an extreme example. Among the 554 targets originally in the top ten, only ten fell to rank 762 or lower. The median new position was 29. I chose 357 before the run and checked its typicality afterward. Start with the [54 searches for property 357](https://a-samadi.com/studies/ai-property-id-search/case357.csv) to see which listing came first.

One text model ranked fictional labels. It saw no images. These counts cannot establish how often a real system links a photo to the wrong property.

Correct listing in the first ten of 900

| Roof query | Before | After |
| --- | --- | --- |
| Arabic | 554 | 155 |
| Persian | 612 | 133 |

In Persian, 480 dropped out and one entered when 357 became ۳۵۷. The difference between totals hides the gain.

## If the total recovers, who is still missing?

In Ahmadreza Samadi’s Arabic text search, 554 of 900 requests returned the right listing in the original ten suggestions. After the digit change, it took 105 suggestions per request to reach 554 again. Only 447 properties appeared both times. The second search lost 107 and gained 107. Use the [paired property IDs](https://a-samadi.com/studies/ai-property-id-search/paired_ids.csv) to see which earlier matches went missing.

Property 357 fell from first to 762nd. Property 128 went from 13th to 100th. It ranked worse, yet the larger list let it through. The two changes cancel in the total.

I compared the longer lists after seeing the results. Both the digits and the list size changed. I did not measure review time.

[Compare the property IDs · CSV](https://a-samadi.com/studies/ai-property-id-search/paired_ids.csv)

A help centre can answer more questions overall while losing an answer it used to find. [Test the first three search results in English, Persian and Arabic.](https://a-samadi.com/studies/ai-multilingual-search-evaluation/)

## How many checks did the 554 matches take?

In Ahmadreza Samadi’s test of 900 fictional Arabic searches, finding 554 matches took 5,122 checks with ten results. After the digit change, finding 554 matches with 105 results took 56,955 or 56,956 checks. These are calculated inspections. No reviewer was timed.

Count one check per listing, in order. Stop at the right ID or at the end. The 346 unsuccessful searches alone used 346 × 105 = 36,330 checks. Listing 756 tied at positions 24 and 25, which explains the one-check difference. [Check the inspection counts · CSV](https://a-samadi.com/studies/ai-property-id-search/review-work.csv)

Could you skip the difficult requests? Suppose you knew the new ranks and could skip any request for free. You still have to read each chosen list from the top. Even with all 900 listings available, 5,122 checks would cover at most 340 matches. The cheapest 341 need at least 5,132 checks in total. [Download the offline calculator, source and tests · ZIP](https://a-samadi.com/studies/ai-property-id-search/Samadi-Search-Work-1.0.zip)

Ask a supplier to show both totals at the same limit. At ten results, the changed digits gave 155 matches in 8,146 checks. A direct ID lookup can avoid this work when the issuer and number are trustworthy.

Extract the ZIP and open Samadi-Search-Work.html. Choose Arabic requests. The calculator lets you change the list size or the number of checks.

How far down the list can your team look? [See why the better model changes when the team reviews 50 cases instead of 100 in a retail test.](https://a-samadi.com/studies/ai-repeat-purchase/#next)

Would fewer checks reduce your bill? [Compare two teams that each save 26 minutes a day.](https://a-samadi.com/studies/ai-time-savings/)

For a separate support example, compare the cost of restoring a photo with correcting a floor plan. [Which ten successful retries save money?](https://a-samadi.com/studies/ai-retry-cost/)

## How many AI search results are worth checking before opening the property file?

In Ahmadreza Samadi’s simulation of 900 Arabic property searches, checking up to three results took 73 minutes and 20 seconds less than checking up to ten. The longer list saved 173 file lookups but added 2,956 checks. The answer depends on how long each task takes.

Take five seconds to compare a candidate ID and one minute to find the record in the original files. Stop at the first correct ID. If it never appears, open the file. A limit of zero means going straight to the files. Use an exact lookup first whenever a trusted ID resolves the record.

Arabic queries with digits such as 357. Each row covers the same 900 fictional requests.

| Limit | IDs checked | Files opened |
| --- | --- | --- |
| 0 | 0 | 900 |
| 3 | 2166 | 519 |
| 6 | 3598 | 412 |
| 10 | 5122 | 346 |

At three results, 2,166 checks and 519 file lookups cost 41,970 seconds. At ten, the same work takes 46,370 seconds. Going straight to the files takes 54,000 seconds.

Now type ٣٥٧ instead of 357 and keep the catalogue unchanged. Ten results require 8,146 checks and 745 file lookups. At 85,430 seconds this is slower than opening every file. For Persian queries the lowest time among limits zero through ten moved from six results to zero when 357 became ۳۵۷.

Time the difficult cases separately. If files left after three checks take 90 seconds to retrieve, stopping at three now takes 57,540 seconds in total. The direct route still takes 54,000 if it averages one minute per case. These times are assumptions chosen after inspecting the ranks. They exclude system latency and errors in human review.

[Compare your own times and hourly rate offline (ZIP)](https://a-samadi.com/studies/ai-property-id-search/Samadi-Property-Review-1.0.zip) · [All 44 options (CSV)](https://a-samadi.com/studies/ai-property-id-search/review-lookup.csv) · [Check the original ranks](https://a-samadi.com/studies/ai-property-id-search/paired_ids.csv)

[When should a person check a property claim?](https://a-samadi.com/writing/ai-human-review-real-estate.html)

## Can the same review workload hide a false property match?

Yes. In Ahmadreza Samadi’s English test of 900 fictional property files, two arrangements both sent 890 files to review. One accepted ten correct matches. The other accepted nine correct matches and one wrong one.

One text model searched four photo labels per file. I required all four searches to pick the same listing first, then held every file claiming a listing already claimed by another agreed file in its batch. I used nine batches of 100 files, ordered by ID from 100 to 999.

English text · 900 files · one swap at a time

| Files exchanged | For review | Accepted | Wrong among accepted |
| --- | --- | --- | --- |
| None | 891 | 9 | 0 |
| 100 and 507 | 890 | 10 | 0 |
| 100 and 508 | 890 | 10 | 1 |

All four searches picked listing 507 for each of files 507, 508 and 509. File 100 had no agreement. Swap 100 with 507 and the correct file now stands alone in its new batch. Start over and swap 100 with 508 instead. This time the wrong file stands alone and passes.

The rankings never changed. I checked all 360,000 ways to exchange two files across batches in this example. The comparison followed an earlier test and measures no live error rate. The model saw text alone.

Ask for the IDs behind each automatic match. If each listing can belong to just one file, check for conflicts across the whole delivery. That check can still miss a unique wrong match. Use a trusted ID directly when you have one.

All 360,000 swaps by outcome

| For review | Accepted | Wrong among accepted | Swaps |
| --- | --- | --- | --- |
| 890 | 10 | 0 | 800 |
| 890 | 10 | 1 | 1600 |
| 891 | 9 | 0 | 357600 |

Each row counts the swaps that produced that result. The ZIP includes swaps.csv with one example for each row.

[Try two different swaps offline (ZIP)](https://a-samadi.com/studies/ai-property-id-search/Samadi-Property-Batches-1.0.zip) · [Earlier four-label experiment and code](https://github.com/ahmadreza-smdi/ai-decision-check/blob/listing-agreement-v1.0.0/property/agreement/README.md)

Extract the ZIP and open English.html. The two swaps each start from the original order.

## Can your reviewer find the right record?

Ask to see the list before the final ID check. Keep the catalogue and the words fixed. Change only how the query number is written. Record the target’s rank both times, including a missing result.

Why check the ID first?

This register has one verified issuer, no duplicates and three equivalent ways to write a number. Matching that number directly retrieves all 900 by construction. Formatting both sides as 357 and still using text search retrieved just 554 in the Arabic roof test at ten results.

I would match a trusted ID before narrowing the list. With more than one issuer, check whose number it is, preserve significant zeros and send ambiguous records to a person.

If AI reads the ID from a document, check the number separately. A high score across all fields can hide a wrong ID. [How many files passed the accuracy test?](https://a-samadi.com/studies/ai-document-accuracy/)

[Recalculate the ranks offline · HTML](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/property-search-v1.0.0/Samadi-Listing-357.html) Open Samadi-Listing-357.html on your device. Choose Arabic search text and a ten-result limit. In the second comparison, try 105. Download both lists and compare the property numbers.

[Check whether the photo belongs on the listing](https://a-samadi.com/studies/business-ai/#photo-test)

Even when both suppliers find unit 304, they can both reject its verified photo. [Which two agreements would you check?](https://a-samadi.com/studies/ai-vendor-scorecard/)

What if the owner reports the same photo error again? [Check when a second request changes the cheaper support offer.](https://a-samadi.com/studies/ai-cost-per-resolution/)

## Can a listing have the right photos and the wrong cover?

Yes. In Ahmadreza Samadi’s fictional test, four of 12 arrangements put the right photos on both listings. Only one of those four also put the approved photo first on both.

Both listings should open with the same lobby photo. Unit 304 also needs its kitchen and 403 its balcony. Put the lobby first on both, then swap the kitchen and balcony. Both covers still pass.

All 12 arrangements of four photo copies

| Correct on both listings | Arrangements |
| --- | --- |
| Photos and covers | 1 |
| Photos only | 3 |
| Covers only | 1 |
| Neither check passes | 7 |

I counted the two lobby copies as identical and allowed both to land on one listing. These are possible arrangements. The test compares IDs. It measures no AI model or supplier error rate.

Keep the approved list from before delivery. Ask for the listing ID, display position and photo ID on every row. In a longer gallery, two later photos can trade places while both checks pass. Compare every position and verify the live page.

[Check the photo order offline (ZIP)](https://a-samadi.com/studies/ai-property-id-search/Samadi-Listing-Covers-1.0.zip) · [All 12 arrangements (CSV)](https://a-samadi.com/studies/ai-property-id-search/listing-covers.csv)

Extract the ZIP and open Check.html. Compare anonymous IDs and positions. To check the files themselves, use the earlier example with four text files standing in for photos. [Compare files by listing on GitHub](https://github.com/ahmadreza-smdi/ai-decision-check/blob/photo-files-v1.0.0/property/files/README.md)

## How the search was tested

I ran a multilingual MiniLM text model on numbers 100 to 999. Each catalogue contained one listing per number. The search referred to a roof or kitchen. Every correct listing was present. The [48,600 rankings](https://a-samadi.com/studies/ai-property-id-search/ranks.csv) show the highest and lowest possible rank when scores tie.

How were ties counted?

The 48,600 rankings cover three languages, two subjects and three digit sets on each side. Scores were rounded to seven decimal places. No tie affected the target at ten results. At twenty results two targets straddled the cutoff. I counted them separately. The same records appear repeatedly.

[Earlier exercise on property records](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/photo-retest-v1.0.0)

### Citation

Ahmadreza Samadi (2026). [Can AI search miss the same property ID?](https://a-samadi.com/studies/ai-property-id-search/) [Download this reference · RIS](https://a-samadi.com/studies/ai-property-id-search/samadi-ai-property-id-search-en.ris) [Original code, method and version on GitHub](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/property-search-v1.0.0)

AI assisted with the analysis, code, writing and translations. There has been no independent human review.

## Repeat the comparison

### Property IDs in multilingual AI search

[Property 357 · CSV](https://a-samadi.com/studies/ai-property-id-search/case357.csv) [Entries and exits · CSV](https://a-samadi.com/studies/ai-property-id-search/from_ascii_10.csv) [Six list sizes · CSV](https://a-samadi.com/studies/ai-property-id-search/depths.csv) [48,600 rankings · CSV](https://a-samadi.com/studies/ai-property-id-search/ranks.csv) [Compare the property IDs · CSV](https://a-samadi.com/studies/ai-property-id-search/paired_ids.csv) [Vectors, code and results · ZIP](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/property-search-v1.0.0/Samadi-Property-Search-Study-1.0.zip)

The GitHub study archive includes the saved vectors, Python code, a buyer trial and both offline tools. Model weights are excluded.
