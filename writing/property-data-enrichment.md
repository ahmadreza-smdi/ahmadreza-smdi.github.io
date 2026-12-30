---
canonical: "https://a-samadi.com/writing/property-data-enrichment.html"
language: "en"
title: "How does property data enrichment connect the right records?"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/writing/property-data-enrichment.html#article", "datePublished": "2026-10-10T20:30:06+03:30", "dateModified": "2026-12-30T07:53:57+03:30"}, {"entity": "https://a-samadi.com/writing/property-data-enrichment.html", "dateModified": "2026-12-30T07:53:57+03:30"}]
---

Practical guide · Property data

# How does property data enrichment connect the right records?

A genuine photo can still be on the wrong listing. In this fictional AI test, both records use the same numbering system. Keep listing 357 fixed and verify each photo’s source. The system should attach the photo of property 357 and flag the photo of 852 for review. [Try all four cases](https://a-samadi.com/studies/business-ai/#photo-test).

## Key points

- Resolve the property identity before merging records.

- Keep capture, event and update dates separate.

- A joined record still needs evidence and human review.

By [Ahmadreza Samadi](https://a-samadi.com/about.html) · 10 October 2026 · Updated 30 December 2026

[How can sorting replies hide four mistakes when matching photos to listings?](https://a-samadi.com/writing/property-data-enrichment.html#photo-retest)

## What information are we connecting?

An image observation answers a limited question: what appears in that image. A property record may add an identifier, a recorded characteristic or a dated note. The connection is useful when a person can follow each claim back to its source.

I would keep three things together: the property identity, the source of the information and the time it describes. That gives the reviewer a way to distinguish an observation from a recorded statement and decide what needs checking next.

## What do two fictional records show?

Imagine a researcher receives Image A and Record B. Every identifier, date and observation in the table is invented for this teaching example. These are not customer records or an Appraiva result.

Fictional comparison: Image A and Record B

Check

Image A

Record B

Source

An imagery file labelled Image A.

A property record labelled Record B.

Property identity

Label P-17.

Label P-17B; its relationship to P-17 is not supplied.

Evidence date

Image captured 5 March 2024.

A note says roof work was completed 7 April 2025.

Source update date

Upload date not supplied.

Record updated 12 September 2026.

What is visible or recorded

A dark area appears on the roof in the image.

The record contains a statement about completed roof work.

Still unresolved

Which property it shows and what the roof is like now.

Whether it describes the same property and what supports the roof-work statement.

The first task is to establish whether P-17 and P-17B describe the same property. Similar labels alone do not establish that relationship in this example. Until supporting information resolves it, I would keep the records separate and mark the proposed match as unresolved.

## How should the dates change the interpretation?

Suppose a reviewer later confirms that both records refer to the same property. The image still predates the work described in the note. An observation from March 2024 and a statement about April 2025 can describe different moments; they need not be competing accounts of the same condition.

The September 2026 update date does not tell us that the roof was inspected in September. It tells us when this fictional record was updated. I would keep that date separate from the date of the event the note describes.

The dark area is an image observation, not a diagnosis of damage. The roof-work statement is something the record says, not independent confirmation that the work happened. Neither source in this example establishes the roof’s present condition.

## What would a useful combined research note say?

While the identity question remains open, a short research note could preserve the useful information without hiding the gap:

Proposed match: unresolved. Image A is labelled P-17 and was captured on 5 March 2024; a dark area appears on the roof. Record B is labelled P-17B and contains a statement about roof work on 7 April 2025. Its update date is 12 September 2026. Confirm the relationship between the identifiers and inspect the evidence behind the work statement before combining these into one property history.

This is a suggested note format, not a tested matching method. If the relationship is confirmed later, retain the source references and all relevant dates. If it cannot be confirmed, keep that limit visible rather than filling it with a plausible story.

The same principle can guide how results are presented in search: show the source and relevant date beside a claim, with unresolved information visible to the reviewer. This is a design suggestion, not a description of an existing product interface.

### What would I check before using enriched information?

- Resolve the identity. Find supporting information that establishes which property each source describes. Hold an uncertain match for review.

- Read the dates with the claims. Separate image capture, the event described and the record’s update. Ask what information is needed to understand the property now.

- Keep the evidence and the next question. Attach the source reference, state what it supports and record what is still unverified. Choose the next check from that gap.

The useful output is a record someone can inspect and question. Adding more fields alone does not resolve a missing identity link or establish a statement’s accuracy.

## How do I test whether a photo goes on the right listing?

First confirm which property the photo shows. In this fictional test, the photo and listing use the same numbering system. A roof photo belongs to property 357. Put it beside listing 357, then beside listing 852. A system should attach it the first time and flag it for review the second time.

Why change the order too? A rule chosen to fit the answers read just one number per row and got eight decisions right in two rounds. A third ordering of the same four cases exposed the shortcut. The rule attached two photos to the wrong listings and flagged both correct matches. [Check all three rounds](https://github.com/ahmadreza-smdi/ai-decision-check/tree/photo-retest-v1.0.0/property/order).

This exercise tests how a system uses verified IDs. It cannot tell which building appears in a photo. [Download the offline test kit (ZIP)](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/photo-retest-v1.0.0/Samadi-Photo-Retest.zip).

Before scoring, match each reply to its question ID. In the same fictional example, I sorted each round by listing number, lowest first, keeping tied rows in their original order. Round three came back in the order 2, 4, 1, 3. Pasting only the replies beside the original questions turned 8 correct decisions out of 12 into an apparent 12 out of 12. It hid two photos attached to the wrong listings and two unnecessary reviews. [Inspect the twelve rows (CSV)](https://a-samadi.com/assets/resources/samadi-photo-returns-v1.csv) · [Match the replies offline (ZIP)](https://a-samadi.com/assets/resources/Samadi-Photo-Returns-1.0.zip).

Which photo did the listing show first? In a separate fictional delivery, both listings need the same lobby photo as their cover. Swap the kitchen and balcony and both covers still look right. [Check all 12 photo arrangements and test your own list](https://a-samadi.com/studies/ai-property-id-search/#covers).

What happens before the photo reaches a reviewer? In my Arabic text test, the right listing fell from first to 762nd when I changed 357 to ٣٥٧. [Try the same number in three formats](https://a-samadi.com/studies/ai-property-id-search/)

### Do matching coordinates mean the same sale?

Two units can share a map pin. Before merging their records, compare the unit, transaction ID and date. Using [historical sales from Taiwan in the UCI archive](https://doi.org/10.24432/C5J30W), I took the median unit price of the five nearest sales from earlier periods. In 111 of 157 tests, at least two shared coordinates. In 26, all five did.

Keeping the latest earlier sale at each of the five nearest locations reduced absolute error in 28 tests, increased it in 52 and left it unchanged in 77. You can [see which sales entered each estimate](https://github.com/ahmadreza-smdi/ai-decision-check/blob/comparable-sales-v1.0.0/property/comparables/README.md). This comparison uses distance alone. It cannot establish duplicate sales or estimate current prices.

### Which valuation errors would a list of 29 files miss?

In my [review test on 157 historical sales in Taiwan](https://github.com/ahmadreza-smdi/ai-decision-check/blob/valuation-review-v1.0.0/property/review/README.md), 37 estimates missed the recorded unit price by at least 20%. I ranked files by distance to the fifth nearest earlier sale, farthest first. The 29 files selected across four periods included 13 large errors and left 24 out.

Ranking by the price range of the five sales instead [put 9 large errors on the list](https://github.com/ahmadreza-smdi/ai-decision-check/blob/valuation-review-v1.0.0/property/review/results.csv). The two lists shared just 8 files. Check a sample of the excluded files before relying on either rule. Selection does not show how many errors a reviewer would correct.

With 45 places, both lists contain 15 large errors. [How many more files do you need to check to establish the tie?](https://a-samadi.com/tools/compare-review-queues/)

### Which errors reached the next 16 places?

In my test on 157 historical sales in Taiwan, expanding the review list from 29 to 45 files brought in 2 more large errors by distance and 6 by price range. The second list started four errors behind. Both ended with 15. [Compare the two rankings for every sale (CSV)](https://a-samadi.com/tools/compare-review-queues/review-capacity.csv).

I kept the estimates fixed and raised the share selected in each of four periods from 20% to 30%, rounding down each time. Filter each group column separately to “added”. To read prices in the original units, divide columns ending in x100 by 100. Only sale 378 appears in both sets of 16. The [original rankings](https://github.com/ahmadreza-smdi/ai-decision-check/blob/valuation-review-v1.0.0/property/review/trace.csv) break ties by lower sale ID. Ties at these cutoffs do not change the error counts.

Analysis by Ahmadreza Samadi with AI assistance. I used [I-Cheng Yeh’s Real Estate Valuation data](https://archive.ics.uci.edu/dataset/477/real+estate+valuation+data+set) to calculate ranks and flag estimates at least 20% above or below the recorded unit price. Data and derived table under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Import the two studies and dataset (RIS)](https://a-samadi.com/tools/compare-review-queues/property-sources.ris).

### How can a false match survive a property data check?

Suppose each property file belongs to a different listing. What if three files all point to listing 507? Check them together and you can hold all three. Check one file in a different batch and the single match can slip through. In my fictional text search, moving the wrong file left the same number of records for review as moving the right one. [Compare the two batches of property records and see which file was accepted](https://a-samadi.com/studies/ai-property-id-search/#false-matches).

### How does this connect to my work?

Ahmadreza Samadi is Co-Founder & CTO of [Appraiva](https://a-samadi.com/work/appraiva.html), a US company based in Cleveland, Ohio. He works remotely from Dubai. Appraiva builds AI tools that help real estate investors and developers find distressed and off-market properties through imagery analysis and enriched property data.

The fictional records and proposed review steps above illustrate questions around those connections. They do not report a performed company test, a customer outcome or a particular Appraiva feature.

## Practise the next evidence check

Try [Evidence before answers, an offline English practice lab (ZIP)](https://a-samadi.com/assets/resources/evidence-before-answers.zip): six fictional cases, eighteen answer-specific explanations and six review questions. Explore property identity, evidence dates, geographic scope, uncertainty and cost per accepted result. Extract the complete package and open index.html; no account or installation is needed. The invented examples are educational, not a company result, benchmark or professional assessment.

## Continue with the evidence behind a property decision

[What AI home-value estimates miss](https://a-samadi.com/writing/ai-home-value-estimates.html) examines incomplete property facts and uncertainty around an automated estimate. [Where AI should stop in real estate](https://a-samadi.com/writing/ai-human-review-real-estate.html) explains preparation, verification and the client’s decision. The [AI in real estate reading path](https://a-samadi.com/topics/ai-real-estate.html) connects these questions with the broader research workflow.

Continue with the [AI property decisions reference](https://a-samadi.com/writing/ai-human-review-real-estate.html) and the [practical decision tool](https://a-samadi.com/tools/valuation-range.html).

## Primary sources and scope

These three primary sources were opened on 20 October 2026. Access dates do not establish a new source publication date.

- [US Census Bureau: Understanding Geographic Identifiers](https://www.census.gov/programs-surveys/geography/guidance/geo-identifiers.html). US geographic identifiers, not Dubai property identifiers.

- [US Census Bureau: Census Geocoding Services](https://www.census.gov/data/developers/data-sets/Geocoding-services.html). US address-geocoding service documentation.

- [NIST: AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework). AI RMF 1.0 released January 2023.

The examples and proposed methods are editorial teaching work. They are not company results or independently certified findings. Educational, not financial advice.
