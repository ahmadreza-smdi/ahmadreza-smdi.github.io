---
canonical: "https://a-samadi.com/studies/ai-property-id-search/"
language: "en"
title: "Can AI search miss the same property ID? | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/studies/ai-property-id-search/#page", "dateModified": "2026-12-25T17:12:29+03:30"}]
---

Business AI tests · Property search

# Can AI search miss the same property ID?

In a text search of 900 fictional listings, changing 357 to ٣٥٧ in an Arabic request for a roof photo moved the right listing from first to 762nd. Few listings fell that far.

[What changed?](https://a-samadi.com/studies/ai-property-id-search/#example) [Try the test](https://a-samadi.com/studies/ai-property-id-search/#review) [Method](https://a-samadi.com/studies/ai-property-id-search/#method) [Data and code](https://a-samadi.com/studies/ai-property-id-search/#data)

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

In Ahmadreza Samadi’s Arabic test, writing the same property numbers with Arabic-Indic digits moved 399 of 900 correct listings out of the top ten. None entered. The catalogue kept Western digits throughout.

After inspecting the results I tried a wider list. With Arabic-Indic digits, even 100 results included the target in only 542 cases. Ten results with Western digits covered 554.

Property 357 was an extreme example. Among the 554 targets originally in the top ten, only ten fell to rank 762 or lower. The median new position was 29. I chose 357 before the run and checked its typicality afterward.

One text model ranked fictional labels. It saw no images. These counts cannot establish how often a real system links a photo to the wrong property.

Correct listing in the first ten of 900

| Roof query | Before | After |
| --- | --- | --- |
| Arabic | 554 | 155 |
| Persian | 612 | 133 |

In Persian, 480 dropped out and one entered when 357 became ۳۵۷. The difference between totals hides the gain.

## If the total recovers, who is still missing?

In Ahmadreza Samadi’s Arabic text search, 554 of 900 requests returned the right listing in the original ten suggestions. After the digit change, it took 105 suggestions per request to reach 554 again. Only 447 properties appeared both times. The second search lost 107 and gained 107.

Property 357 fell from first to 762nd. Property 128 went from 13th to 100th. It ranked worse, yet the larger list let it through. The two changes cancel in the total.

I compared the longer lists after seeing the results. Both the digits and the list size changed. I did not measure review time.

[Compare the property IDs · CSV](https://a-samadi.com/studies/ai-property-id-search/paired_ids.csv)

## Can your reviewer find the right record?

Ask to see the list before the final ID check. Keep the catalogue and the words fixed. Change only how the query number is written. Record the target’s rank both times, including a missing result.

Why check the ID first?

This register has one verified issuer, no duplicates and three equivalent ways to write a number. Matching that number directly retrieves all 900 by construction. Formatting both sides as 357 and still using text search retrieved just 554 in the Arabic roof test at ten results.

I would match a trusted ID before narrowing the list. With more than one issuer, check whose number it is, preserve significant zeros and send ambiguous records to a person.

[Recalculate the ranks offline · HTML](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/property-search-v1.0.0/Samadi-Listing-357.html) Open Samadi-Listing-357.html on your device. Choose Arabic search text and a ten-result limit. In the second comparison, try 105. Download both lists and compare the property numbers.

[Check whether the photo belongs on the listing](https://a-samadi.com/studies/business-ai/#photo-test)

## How the search was tested

I ran a multilingual MiniLM text model on numbers 100 to 999. Each catalogue contained one listing per number. The search referred to a roof or kitchen. Every correct listing was present.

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
