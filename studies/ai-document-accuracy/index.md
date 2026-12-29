---
canonical: "https://a-samadi.com/studies/ai-document-accuracy/"
language: "en"
title: "Document AI accuracy vs pass rate | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/studies/ai-document-accuracy/#page", "datePublished": "2026-12-29T05:12:12+03:30", "dateModified": "2026-12-29T16:57:26+03:30"}]
---

Document AI · A test for buyers

# A 97% average. Did 95% of files score at least 95%?

No. In DocuBench, DocuPipe high had the highest average score at 97.02%. Only 62 of 72 documents reached 95%. That’s a pass rate of 86.11%. To meet this example rule, seven more files would have to pass.

[Compare two batches](https://a-samadi.com/studies/ai-document-accuracy/#results) [When three agree](https://a-samadi.com/studies/ai-document-accuracy/#agreement) [Test your rule](https://a-samadi.com/studies/ai-document-accuracy/#next) [Cite this analysis](https://a-samadi.com/studies/ai-document-accuracy/#cite)

[Ahmadreza Samadi](https://a-samadi.com/about.html) · AI-assisted analysis and writing

DocuPipe high · 72 files at each cutoff

| Minimum score | Passed | Below |
| --- | --- | --- |
| 90% | 65 | 7 |
| 95% | 62 | 10 |
| 99% | 40 | 32 |
| 100% | 31 | 41 |

95% of 72 is 68.4. You need 69 whole files. None of the ten configurations got 69 files to a score of 95% or higher.

## Can the same average give two different answers?

Imagine two invoice trials. In batch A, 69 invoices score 98% and three score 74%. In batch B, 60 score 99% and twelve score 87%. Both average exactly 97%.

A meets the rule exactly. B needs nine more passes. The three lowest scores are all in A, so you might still want to inspect those invoices first.

[Compare the 72 fictional pairs (CSV)](https://a-samadi.com/studies/ai-document-accuracy/same-average.csv)

Illustration · 69 passes required

| Batch | Passed | Shortfall |
| --- | --- | --- |
| A | 69 | 0 |
| B | 60 | 9 |

Each invoice counts once, regardless of how many fields it contains.

## What if the report rounds every score?

In the published data, file ENoM9faK scored about 94.77% under DocuPipe high. It displays as 95% to the nearest whole percent. Counting from that display gives 63 passes. Counting from the original scores gives 62.

Change only the required share to 87.5%. Now 63 files must pass. Rounding first would turn a miss into a pass. Across all 720 scores, rounding first adds 11 apparent passes at the 95% cutoff. A file can appear under several configurations.

[All 40 comparisons (CSV)](https://a-samadi.com/studies/ai-document-accuracy/pass-rates.csv) · [See which files two systems disagree on](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/document-scores-v1.0.0)

## Can JSON pass validation and still contain wrong values?

Yes. Of 132 outputs that passed JSON Schema validation, 48 scored below 95% against the reference answers. Three AI systems processed the same 72 DocuBench documents.

Suppose a supplier promises delivery in 12 days. A field that accepts any integer also accepts 99. Ask the vendor to show you the line in the quote that supports the number.

[How to check a delivery date against a quote](https://a-samadi.com/writing/structured-output-source-checks.html)

Scores among outputs that passed validation

| System | Valid | Below 95% | Full score |
| --- | --- | --- | --- |
| Claude Sonnet 5 | 52 | 20 | 22 |
| GPT-5.5 | 36 | 13 | 18 |
| Gemini 3.5 Flash | 44 | 15 | 22 |

Of 216 runs, seven reported failure. Another 77 outputs failed validation. Of those, 21 scored 100% despite a data type mismatch. The benchmark grades selected fields. Your software may reject a value even if the answer earns full credit.

[Inspect all 216 runs (CSV)](https://a-samadi.com/studies/ai-document-accuracy/schema-results.csv)

## When should you switch to a backup?

Gemini 3.5 Flash reached 95% on 40 of 72 documents. Switching to DocuPipe high after a reported failure raised that count to 47. Switching on schema errors as well brought it to 53.

The extra rule sent 21 more documents to the backup. Seven went from fail to pass. One went the other way, from 100% to 89.74%. On ten more documents the backup would have passed, but neither check triggered a switch.

I replayed published results and graded the chosen output by score alone. I did not check the backup against the schema or measure cost. On your own files, count lost passes as well as gains and price the extra calls.

Count the backup call once. [Did the agent summary repeat its cost?](https://a-samadi.com/tools/ai-duplicate-charges/#checks)

[Inspect the cases offline with the reader, data and code (ZIP)](https://a-samadi.com/studies/ai-document-accuracy/Samadi-JSON-Schema-1.0.zip)

Extract the ZIP and open Schema.html. Choose “Pass lost” to inspect the switch that hurt.

[Earlier study of switching on failure alone](https://github.com/ahmadreza-smdi/ai-decision-check/blob/document-fallback-v1.0.0/document-fallback/README.md) · [Download the earlier fallback calculator (HTML)](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/document-fallback-v1.0.0/Samadi-Document-Fallback.html)

## Can three AI systems agree on a value that differs from the document reference?

Yes. All three systems returned the same value for 491 fields. Seven of those values differed from the reference under exact comparison. Six of the seven matched under a looser rule.

Should a third system check the quantity on an order? First decide what counts as a match. Removing punctuation makes the text “1.2” match “12”. That could change the quantity you order.

Claude Sonnet 5 and GPT-5.5 agreed on 496 fields. Requiring Gemini 3.5 Flash to agree added five reviews. Three of the five concerned a value that differed from the reference. The other two matched it.

[The AI read both order quantities correctly. Can the warehouse promise 10 units and 5 more when only 12 are free?](https://a-samadi.com/tools/ai-inventory-check/#rule)

What happens to 600 fields under the exact rule?

| Fields | Two agree | Three agree |
| --- | --- | --- |
| Sent for review | 104 | 109 |
| Kept without review | 496 | 491 |
| Kept but different from reference | 10 | 7 |

[Compare the three pairs by file (CSV)](https://a-samadi.com/studies/ai-document-accuracy/field-agreement.csv)

[Test a third check offline with the data and code (ZIP)](https://a-samadi.com/studies/ai-document-accuracy/Samadi-Field-Agreement-1.0.zip)

Extract the ZIP and open Agreement.html. Change the rule or enter counts from a trial. The calculator needs no document text.

## What should I ask a supplier for?

Before the trial, agree on the files, the scoring rule, the cutoff and the required share. Ask for the unrounded score for every file, including failures. Check critical fields separately. An invoice can score highly with the wrong bank account.

[Download the offline calculator, scores and code (ZIP)](https://a-samadi.com/studies/ai-document-accuracy/Samadi-Document-Pass-Rates-1.0.zip)

Extract the ZIP and open Pass-rates.html. Change the thresholds or enter just your counts. You can leave the documents on your own system.

## How to check the result

I counted scores for the same 72 documents under ten configurations in DocuBench v0.2.0. DocuPipe high averaged 97.02%. At a 95% cutoff, 62 of 72 passed. The example requires 69.

I chose these thresholds after seeing the results. I used published scores and ran no models. DocuPipe publishes the benchmark and is one of the participants.

I checked each successful run against its document schema without format checks or type conversion. For 46 schemas with no version I used draft 2020-12. Repeating those checks with draft 7 gave the same outcomes. The other 26 specified draft 7.

I counted 600 nonblank reference fields outside lists. They came from 53 of the 72 DocuBench documents. Each of the seven remaining differences came from a different file. I did not measure review time or check whether anyone corrected them.

I compared values at the same field path. A missing answer went to review. The second rule ignored case, spaces and punctuation and rounded numbers to six decimal places. A difference may be formatting. Check important fields against the original document.

[DocuBench reference answers](https://github.com/DocuPipe/DocuBench/tree/62566c81e84089f23bf93b6ba4cccc2ec32d2259/labels) · [When three agree](https://a-samadi.com/studies/ai-document-accuracy/#agreement)

[Document schemas](https://github.com/DocuPipe/DocuBench/tree/62566c81e84089f23bf93b6ba4cccc2ec32d2259/schemas) · [Published outputs](https://github.com/DocuPipe/DocuBench/tree/62566c81e84089f23bf93b6ba4cccc2ec32d2259/results) · [Scoring rules](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/docs/scoring.md)

How did I count the passes?

I kept zero scores and excluded the final summary row. Each published document score reflects the fields the benchmark checks. I compared that score directly with the minimum and counted equality as a pass. For the display test I rounded half up.

Pass rate is the number passing divided by all files tested. Multiply the number tested by the required share. Round up any fraction of a file. Subtract the passes to find how many more you need, with a minimum shortfall of zero.

Source data by Uri Merhav and Nitai Dean. I calculated the pass rates and added the fictional batches. [Original DocuBench scores](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/results/summary.csv) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

These 72 deliberately difficult documents cannot predict a production pass rate. A passing score alone cannot justify automatic approval.

### Cite this analysis

Ahmadreza Samadi (2026). [Document AI accuracy vs pass rate](https://a-samadi.com/studies/ai-document-accuracy/) · [RIS](https://a-samadi.com/studies/ai-document-accuracy/samadi-ai-document-accuracy-en.ris)

Prepared with AI assistance. No independent review.

## Related comparisons

[Check six more claims alongside the document pass rate](https://a-samadi.com/tools/ai-pilot-checklist/)

[Find the four document accuracy tables and check their columns](https://a-samadi.com/tools/business-ai-data/#ai-document-accuracy-pass-rates)

[See which 9 silent choices a two-document test would leave out](https://a-samadi.com/tools/ai-document-sample/#compare)

[Check the row and year. Which 2026 AI use figure applies to a Spanish firm of 80 people?](https://a-samadi.com/tools/ai-use-by-firm-size/#spain)

[Can two AI systems agree and both be wrong?](https://a-samadi.com/studies/ai-vendor-scorecard/) · [Compare AI suppliers](https://a-samadi.com/studies/business-ai/)
