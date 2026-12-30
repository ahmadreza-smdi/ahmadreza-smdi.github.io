---
canonical: "https://a-samadi.com/tools/business-ai-data/"
language: "en"
title: "Business AI data finder | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/tools/business-ai-data/#tool", "dateModified": "2026-12-30T16:02:13+03:30"}]
---

# Business AI data finder

Which file tells you who got a confirmation without a booking? Start with outcomes.csv. The unsupported_yes column flags each run where someone was told to come without a saved booking.

Ahmadreza Samadi’s data finder covers 43 CSV files from 18 business AI studies. Pick a question below or search all 474 column entries in the offline edition.

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Prepared with AI assistance. No independent review.

## Find a CSV by subject

- [Bookings and supplier trials](https://a-samadi.com/tools/business-ai-data/#decisions)

- [Documents and sources](https://a-samadi.com/tools/business-ai-data/#documents)

- [Search and property records](https://a-samadi.com/tools/business-ai-data/#search)

- [Costs and repeat purchases](https://a-samadi.com/tools/business-ai-data/#costs)

- [Business AI adoption](https://a-samadi.com/tools/business-ai-data/#adoption)

[What share of booking confirmations were wrong?](https://a-samadi.com/tools/business-ai-data/#rates)

[Find a calculator or test for your next decision](https://a-samadi.com/tools/)

## Search on your device

Extract the ZIP and open Finder-en.html. Try unsupported_yes or a file name. Choose a saved file to match it by content even if you renamed it.

[Download the data finder in three languages (ZIP)](https://a-samadi.com/tools/business-ai-data/Samadi-Data-Finder-1.2.zip)

Search and file checks stay on this device. The ZIP contains an index. Opening a CSV or study link requires an internet connection.

[Earlier finder for 42 files (v1.1 ZIP)](https://a-samadi.com/tools/business-ai-data/Samadi-Data-Finder-1.1.zip) · [Table descriptions for v1.1 (JSON)](https://a-samadi.com/tools/business-ai-data/datapackage.json)

[Previous edition for reproducing earlier results (v1.0 ZIP, 29 December 2026)](https://a-samadi.com/tools/business-ai-data/Samadi-Data-Finder-1.0.zip)

## What share of booking confirmations were wrong?

In Ahmadreza Samadi’s fictional test of the one-slot rule, 36 of 106 positive replies promised a booking the calendar had not saved. That is 34.0% of confirmations. Each of the 70 runs had two visitors.

The calendar rejected a second booking, but the reply still used an earlier check of availability. Ask whether the report counts runs, confirmations or all replies.

- Runs with a mistaken confirmation · 36/70 · 51.4%

- Positive replies with no booking · 36/106 · 34.0%

- All replies that promised a missing booking · 36/140 · 25.7%

For a customer who received a yes, use positive replies as the denominator. For the team investigating incidents, count affected runs. The counts coincide here because there is at most one mistaken confirmation per run.

Another rule had zero confirmations without a booking, yet it saved two visitors in 36 runs. Check both the saved bookings and the replies before calling a workflow reliable.

This is a simulation of four rules. No supplier or model took part. The event orders need not be equally common in practice.

[Rates for all four rules (CSV)](https://a-samadi.com/tools/business-ai-data/confirmation-rates.csv) · [Read the booking study](https://a-samadi.com/studies/ai-booking-confirmations/) · [Check the rule labels on GitHub](https://github.com/ahmadreza-smdi/ahmadreza-smdi/blob/92818bc648714029ba2f477e48a63fadef9b1105/docs/reading/business-ai/data/README.md)

## Which table measures human review time?

Two tables have 44 rows each. For property searches, use checks and file_lookups in review-lookup.csv to compare how many records staff would open at each result limit. For failed AI tasks, use minutes and saved_usd in review-minutes.csv to see when review cancels the savings from retrying. Both examples use assumed times.

[Property search time](https://a-samadi.com/tools/business-ai-data/#ai-property-id-search-review-lookup) · [Retry costs after review](https://a-samadi.com/tools/business-ai-data/#ai-retry-cost-review-minutes)

## How to read these tables

Each file has its own unit. The three files called figures.csv have the same headers and six data rows each. Check the sector before using a percentage.

Use the study for its methods, original data sources and terms. Several examples use invented records. The catalogue counts data rows without the header and does not grant new reuse rights.

[Download the data package description (JSON)](https://a-samadi.com/tools/business-ai-data/datapackage-1.2.json) · [See the AI pilot checklist](https://a-samadi.com/tools/ai-pilot-checklist/)

## Bookings and supplier trials

Final booking state for one event order and rule · 280 data rows · [outcomes.csv](https://a-samadi.com/studies/ai-booking-confirmations/outcomes.csv) · [Study](https://a-samadi.com/studies/ai-booking-confirmations/)

One event in a booking run · 2240 data rows · [steps.csv](https://a-samadi.com/studies/ai-booking-confirmations/steps.csv) · [Study](https://a-samadi.com/studies/ai-booking-confirmations/)

Two selected checks in one fictional scenario · 672 data rows · [two-checks.csv](https://a-samadi.com/studies/ai-vendor-scorecard/two-checks.csv) · [Study](https://a-samadi.com/studies/ai-vendor-scorecard/)

Pair of omitted bakery orders · 36 data rows · [case-coverage.csv](https://a-samadi.com/studies/ai-vendor-scorecard/case-coverage.csv) · [Study](https://a-samadi.com/studies/ai-vendor-scorecard/)

Omitted orders with both final grades · 144 data rows · [pilot-outcomes.csv](https://a-samadi.com/studies/ai-vendor-scorecard/pilot-outcomes.csv) · [Study](https://a-samadi.com/studies/ai-vendor-scorecard/)

English test input and expected action · 24 data rows · [answers-en.csv](https://a-samadi.com/studies/ai-instruction-test/answers-en.csv) · [Study](https://a-samadi.com/studies/ai-instruction-test/)

Persian test input and expected action · 24 data rows · [answers-fa.csv](https://a-samadi.com/studies/ai-instruction-test/answers-fa.csv) · [Study in Persian](https://a-samadi.com/fa/studies/ai-instruction-test/)

Arabic test input and expected action · 24 data rows · [answers-ar.csv](https://a-samadi.com/studies/ai-instruction-test/answers-ar.csv) · [Study in Arabic](https://a-samadi.com/ar/studies/ai-instruction-test/)

## Documents and sources

[Would a test with only two documents have caught the $300 chair invoice?](https://a-samadi.com/tools/ai-document-sample/#chairs)

Count for a condition and response category · 161 data rows · [breakdown.csv](https://a-samadi.com/studies/ai-document-conflicts/breakdown.csv) · [Study](https://a-samadi.com/studies/ai-document-conflicts/)

Coverage at one record limit · 4 data rows · [limits.csv](https://a-samadi.com/studies/ai-summary-missing-clauses/limits.csv) · [Study](https://a-samadi.com/studies/ai-summary-missing-clauses/)

Pair of answers and their sources · 24 data rows · [citations.csv](https://a-samadi.com/studies/ai-citation-stability/citations.csv) · [Study](https://a-samadi.com/studies/ai-citation-stability/)

Would both AI answers meet a three-source rule? In Ahmadreza Samadi’s test with one assistant, both replies passed for 18 of 24 questions when repeated citations counted, 10 when each URL counted once and 5 when each host counted once. Different hosts can publish the same report. [Check all 48 answers and count your own links](https://github.com/ahmadreza-smdi/ai-citation-stability/blob/citation-counts-v1.0.0/counts/README.md)

Pass counts at one configuration and threshold · 40 data rows · [pass-rates.csv](https://a-samadi.com/studies/ai-document-accuracy/pass-rates.csv) · [Study](https://a-samadi.com/studies/ai-document-accuracy/)

Two fictional scores for one document · 72 data rows · [same-average.csv](https://a-samadi.com/studies/ai-document-accuracy/same-average.csv) · [Study](https://a-samadi.com/studies/ai-document-accuracy/)

Document and system under one schema dialect · 216 data rows · [schema-results.csv](https://a-samadi.com/studies/ai-document-accuracy/schema-results.csv) · [Study](https://a-samadi.com/studies/ai-document-accuracy/)

Field comparisons by document, pair and rule · 432 data rows · [field-agreement.csv](https://a-samadi.com/studies/ai-document-accuracy/field-agreement.csv) · [Study](https://a-samadi.com/studies/ai-document-accuracy/)

## Search and property records

Rank interval for listing 357 in one search · 54 data rows · [case357.csv](https://a-samadi.com/studies/ai-property-id-search/case357.csv) · [Study](https://a-samadi.com/studies/ai-property-id-search/)

Top ten changes for one comparison with ASCII digits · 36 data rows · [from_ascii_10.csv](https://a-samadi.com/studies/ai-property-id-search/from_ascii_10.csv) · [Study](https://a-samadi.com/studies/ai-property-id-search/)

Search counts at one list length and setting · 324 data rows · [depths.csv](https://a-samadi.com/studies/ai-property-id-search/depths.csv) · [Study](https://a-samadi.com/studies/ai-property-id-search/)

Rank interval for one source and search setting · 48600 data rows · [ranks.csv](https://a-samadi.com/studies/ai-property-id-search/ranks.csv) · [Study](https://a-samadi.com/studies/ai-property-id-search/)

Before and after ranks for one listing and variant · 1800 data rows · [paired_ids.csv](https://a-samadi.com/studies/ai-property-id-search/paired_ids.csv) · [Study](https://a-samadi.com/studies/ai-property-id-search/)

One arrangement of listing photos · 12 data rows · [listing-covers.csv](https://a-samadi.com/studies/ai-property-id-search/listing-covers.csv) · [Study](https://a-samadi.com/studies/ai-property-id-search/)

Review workload for a language, digit style and display limit · 22 data rows · [review-work.csv](https://a-samadi.com/studies/ai-property-id-search/review-work.csv) · [Study](https://a-samadi.com/studies/ai-property-id-search/)

Simulated lookup time by query language, digit style and result limit · 44 data rows · [review-lookup.csv](https://a-samadi.com/studies/ai-property-id-search/review-lookup.csv) · [Study](https://a-samadi.com/studies/ai-property-id-search/)

One allocation of tied results · 64 data rows · [same-total.csv](https://a-samadi.com/studies/ai-multilingual-search-evaluation/same-total.csv) · [Study](https://a-samadi.com/studies/ai-multilingual-search-evaluation/)

Loss weight and position of question 095 · 60 data rows · [review-order.csv](https://a-samadi.com/studies/ai-multilingual-search-evaluation/review-order.csv) · [Study](https://a-samadi.com/studies/ai-multilingual-search-evaluation/)

Counts at one export length · 5 data rows · [export-depth.csv](https://a-samadi.com/studies/ai-multilingual-search-evaluation/export-depth.csv) · [Study](https://a-samadi.com/studies/ai-multilingual-search-evaluation/)

One candidate edit tested · 133 data rows · [repair-checks.csv](https://a-samadi.com/studies/ai-multilingual-search-evaluation/repair-checks.csv) · [Study](https://a-samadi.com/studies/ai-multilingual-search-evaluation/)

## Costs and repeat purchases

Model results for one customer list size · 3 data rows · [summary.csv](https://a-samadi.com/studies/ai-repeat-purchase/summary.csv) · [Study](https://a-samadi.com/studies/ai-repeat-purchase/)

Schedule and billing method · 20 data rows · [schedules.csv](https://a-samadi.com/studies/ai-time-savings/schedules.csv) · [Study](https://a-samadi.com/studies/ai-time-savings/)

Overtime cost for one fictional two-day schedule · 7 data rows · [overtime.csv](https://a-samadi.com/studies/ai-time-savings/overtime.csv) · [Study](https://a-samadi.com/studies/ai-time-savings/)

Mix of expensive and inexpensive fixes · 11 data rows · [handoffs.csv](https://a-samadi.com/studies/ai-retry-cost/handoffs.csv) · [Study](https://a-samadi.com/studies/ai-retry-cost/)

Simulated retry bill by mix of floor plans and photos and total review minutes · 44 data rows · [review-minutes.csv](https://a-samadi.com/studies/ai-retry-cost/review-minutes.csv) · [Study](https://a-samadi.com/studies/ai-retry-cost/)

One support issue under one plan · 24 data rows · [tickets.csv](https://a-samadi.com/studies/ai-cost-per-resolution/tickets.csv) · [Study](https://a-samadi.com/studies/ai-cost-per-resolution/)

One assignment of prices to issues · 7 data rows · [seven-quotes.csv](https://a-samadi.com/studies/ai-cost-per-resolution/seven-quotes.csv) · [Study](https://a-samadi.com/studies/ai-cost-per-resolution/)

## Business AI adoption

[Compare small, medium and large firms in all 27 EU countries from 2024 to 2026](https://a-samadi.com/tools/ai-use-by-firm-size/#countries)

Survey group across years and uses · 1192 data rows · [groups.csv](https://a-samadi.com/studies/business-ai-adoption/groups.csv) · [Study](https://a-samadi.com/studies/business-ai-adoption/)

Warning for a group and column · 3024 data rows · [flags.csv](https://a-samadi.com/studies/business-ai-adoption/flags.csv) · [Study](https://a-samadi.com/studies/business-ai-adoption/)

Definition of one code · 146 data rows · [dictionary.csv](https://a-samadi.com/studies/business-ai-adoption/dictionary.csv) · [Study](https://a-samadi.com/studies/business-ai-adoption/)

Country in one survey wave · 65 data rows · [country-waves.csv](https://a-samadi.com/studies/business-ai-adoption/country-waves.csv) · [Study](https://a-samadi.com/studies/business-ai-adoption/)

Geography in the firm size comparison · 28 data rows · [countries.csv](https://a-samadi.com/studies/ai-adoption-gap/countries.csv) · [Study](https://a-samadi.com/studies/ai-adoption-gap/)

Real estate comparison, one survey value · 6 data rows · [figures.csv](https://a-samadi.com/studies/ai-real-estate-eu/figures.csv) · [Study](https://a-samadi.com/studies/ai-real-estate-eu/)

Construction comparison, one survey value · 6 data rows · [figures.csv](https://a-samadi.com/studies/ai-construction-eu/figures.csv) · [Study](https://a-samadi.com/studies/ai-construction-eu/)

Transport and storage comparison, one survey value · 6 data rows · [figures.csv](https://a-samadi.com/studies/ai-transport-storage-eu/figures.csv) · [Study](https://a-samadi.com/studies/ai-transport-storage-eu/)

One industry or comparison group and purpose · 6 data rows · [eu-ai-share-checks.csv](https://a-samadi.com/studies/eu-ai-share-checks.csv) · [Study 1](https://a-samadi.com/studies/ai-real-estate-eu/) · [Study 2](https://a-samadi.com/studies/ai-construction-eu/) · [Study 3](https://a-samadi.com/studies/ai-transport-storage-eu/)
