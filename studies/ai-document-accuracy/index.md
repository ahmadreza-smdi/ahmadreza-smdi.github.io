---
canonical: "https://a-samadi.com/studies/ai-document-accuracy/"
language: "en"
title: "Document AI accuracy vs pass rate | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/studies/ai-document-accuracy/#page", "datePublished": "2026-12-29T05:12:12+03:30", "dateModified": "2026-12-29T05:12:12+03:30"}]
---

Document AI · A test for buyers

# A 97% average. Did 95% of files score at least 95%?

No. In DocuBench, DocuPipe high had the highest average score at 97.02%. Only 62 of 72 documents reached 95%. That’s a pass rate of 86.11%. To meet this example rule, seven more files would have to pass.

[Compare two batches](https://a-samadi.com/studies/ai-document-accuracy/#results) [Test your rule](https://a-samadi.com/studies/ai-document-accuracy/#next) [Cite this analysis](https://a-samadi.com/studies/ai-document-accuracy/#cite)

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

## What should I ask a supplier for?

Before the trial, agree on the files, the scoring rule, the cutoff and the required share. Ask for the unrounded score for every file, including failures. Check critical fields separately. An invoice can score highly with the wrong bank account.

[Download the offline calculator, scores and code (ZIP)](https://a-samadi.com/studies/ai-document-accuracy/Samadi-Document-Pass-Rates-1.0.zip)

Extract the ZIP and open Pass-rates.html. Change the thresholds or enter just your counts. You can leave the documents on your own system.

## How to check the result

I counted scores for the same 72 documents under ten configurations in DocuBench v0.2.0. DocuPipe high averaged 97.02%. At a 95% cutoff, 62 of 72 passed. The example requires 69.

I chose these thresholds after seeing the results. I used published scores and ran no models. DocuPipe publishes the benchmark and is one of the participants.

How did I count the passes?

I kept zero scores and excluded the final summary row. Each published document score reflects the fields the benchmark checks. I compared that score directly with the minimum and counted equality as a pass. For the display test I rounded half up.

Pass rate is the number passing divided by all files tested. Multiply the number tested by the required share. Round up any fraction of a file. Subtract the passes to find how many more you need, with a minimum shortfall of zero.

Source data by Uri Merhav and Nitai Dean. I calculated the pass rates and added the fictional batches. [Original DocuBench scores](https://github.com/DocuPipe/DocuBench/blob/62566c81e84089f23bf93b6ba4cccc2ec32d2259/results/summary.csv) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

These 72 deliberately difficult documents cannot predict a production pass rate. A passing score alone cannot justify automatic approval.

### Cite this analysis

Ahmadreza Samadi (2026). [Document AI accuracy vs pass rate](https://a-samadi.com/studies/ai-document-accuracy/) · [RIS](https://a-samadi.com/studies/ai-document-accuracy/samadi-ai-document-accuracy-en.ris)

Prepared with AI assistance. No independent review.

## Related comparisons

[Can two AI systems agree and both be wrong?](https://a-samadi.com/studies/ai-vendor-scorecard/) · [Compare AI suppliers](https://a-samadi.com/studies/business-ai/)
