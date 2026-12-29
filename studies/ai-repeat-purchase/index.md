---
canonical: "https://a-samadi.com/studies/ai-repeat-purchase/"
language: "en"
title: "RFM and repeat purchase prediction | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/studies/ai-repeat-purchase/#page", "datePublished": "2026-12-29T00:41:23+03:30", "dateModified": "2026-12-29T07:38:14+03:30"}]
---

Business AI · Retail

# Does spending history help predict a repeat purchase?

Suppose you can review 100 customers every four weeks. Across four such lists, a model using spending history picked 345 cases with another purchase. A simple sorting rule picked 343 or 344. Would that difference justify buying the model?

[Compare list sizes](https://a-samadi.com/studies/ai-repeat-purchase/#results) [Check the next 50](https://a-samadi.com/studies/ai-repeat-purchase/#next) [Cite this study](https://a-samadi.com/studies/ai-repeat-purchase/#cite)

[Ahmadreza Samadi](https://a-samadi.com/about.html) · AI-assisted analysis and writing

Four lists of 100 · same 400 places

| How the list was chosen | Hits |
| --- | --- |
| Model without spend (RF) | 339 |
| Model with spend (RFM) | 345 |
| Purchase days, then recency | 343.5 |

One hit means a listed ID made a qualifying purchase in the next 28 days. The same ID can qualify in several periods.

## Which comparison should the supplier show?

The supplier could show six more hits by comparing the two models. Ask for the rule you can run in a spreadsheet. Sort customers by the number of days they bought something, highest first. For equal counts, put the latest purchase first. Against that rule the model adds just one or two hits.

Why can the rule score 343 or 344?

In October the rule already had 81 hits and one place left. Six IDs tied for that place and three bought again. A random choice adds half a hit on average. The other three lists had 86, 86 and 90. That gives 343.5 expected hits overall.

R counts days since the last purchase. F counts distinct purchase days. M adds gross spend in pounds. The table shows the stronger of the two rules. The reader also shows what happens if you sort by the latest purchase alone.

Expected hits across four lists

| Places per list | Rule | RF | RFM |
| --- | --- | --- | --- |
| 50 | 185.67 | 185 | 184 |
| 100 | 343.5 | 339 | 345 |
| 200 | 603.1 | 619.4 | 636 |

Fractional hits average over tied choices. Each row covers four periods. At 200 places per period the total is 800 places. Counts are rounded to two decimals.

## What if you can review only 50?

Ahmadreza Samadi compared two ranking rules and two logistic regression models on UCI Online Retail. At 50 places per period the model with spend found 184 hits in 200 places. The model without spend found 185. [Counts by list size (CSV)](https://a-samadi.com/studies/ai-repeat-purchase/summary.csv)

### Where did the six extra hits come from?

Across the four lists, the model with spend lost one hit in the first 50 places. It gained seven in positions 51 to 100. A team stopping at 50 would miss the entire advantage.

Each group of positions across four lists

| Positions | RF | RFM |
| --- | --- | --- |
| 1–50 | 185 | 184 |
| 51–100 | 154 | 161 |
| 101–200 | 280.4 | 291 |

This follow-up subtracts one cumulative count from the next. Keep an equal chance for tied cases and a consistent order within each tie. Each model fills the positions with its own ranking. The customers in the same positions may differ.

### A question for your next trial

Before seeing scores, write down how many cases you can review. Ask the supplier to beat your current rule at exactly that capacity. Price the extra work of collecting and maintaining the spending field separately.

This historical test measures who bought again at one UK retailer. It cannot tell you who bought because of a message. Nobody was contacted and no revenue gain was measured.

## How the test worked

Each list used the preceding 84 days. Six periods trained both models. The four test periods began on 11 August, 8 September, 6 October and 3 November 2011. Across 8,263 eligible cases there were 3,120 distinct IDs. The models stayed fixed.

Daqing Chen, Online Retail (2015), UCI Machine Learning Repository. We kept positive lines with an ID, excluded cancellations and grouped by ID and date. Later reversals were not subtracted. Only aggregates are shared. [Source data](https://doi.org/10.24432/C5BW33) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

[Offline comparison (HTML)](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/repeat-purchase-v1.0.0/Samadi-Repeat-Purchase.html) [Code, results and tests (ZIP)](https://a-samadi.com/studies/ai-repeat-purchase/Samadi-Repeat-Purchase-1.0.zip)

[Guide on GitHub](https://github.com/ahmadreza-smdi/ai-decision-check/blob/repeat-purchase-v1.0.0/retail/README.md) · [Reproduce the study](https://github.com/ahmadreza-smdi/ai-decision-check/blob/repeat-purchase-v1.0.0/retail/METHOD.md)

Ahmadreza Samadi used data from one historical retailer with many wholesale customers. Repeat purchases are observed outcomes. The effect of contacting customers is unknown.

### Cite this study

Ahmadreza Samadi (2026). [RFM and repeat purchase prediction](https://a-samadi.com/studies/ai-repeat-purchase/) · [RIS](https://a-samadi.com/studies/ai-repeat-purchase/samadi-ai-repeat-purchase-en.ris)

AI assisted with analysis, code and translation. No independent review.

## Related decisions

A short list can hide a tie. If six customers share the last spot and the file ends at the first one, you cannot see the other five. The same issue arises in search results. [How many rows do you need to check a tie?](https://a-samadi.com/studies/ai-multilingual-search-evaluation/#export)

[How do you compare two AI suppliers with the same score?](https://a-samadi.com/studies/ai-vendor-scorecard/) · [Business AI studies](https://a-samadi.com/studies/business-ai/)
