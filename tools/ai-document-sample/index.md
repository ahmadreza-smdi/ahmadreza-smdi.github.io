---
canonical: "https://a-samadi.com/tools/ai-document-sample/"
language: "en"
title: "What does a two-document AI test miss? | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/tools/ai-document-sample/#tool", "dateModified": "2026-12-29T11:07:32+03:30"}]
---

# What does a two-document AI test miss?

An AI assistant approves $270 for 18 chairs at $15 each. The arithmetic works. The final bill says $300. Would this case make it into your supplier’s test?

In Ahmadreza Samadi’s analysis of fictional English records, testing only two-document cases would miss 9 of the 13 replies that silently picked one side of a conflict. The original question went to three models with every record present.

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Prepared with AI assistance. No independent review.

## Two documents

Silent choices · 4 of 54

Clear warnings · 32 of 54

## Three or four documents

Silent choices · 9 of 54

Clear warnings · 31 of 54

## What changes when the test excludes a whole case?

The 36 public cases with unresolved conflicts split evenly. Each group has 18 cases and three first replies per case. A silent choice takes one side without reporting the disagreement. A clear warning identifies both sides and requires a resolution before proceeding.

Counting only clear warnings gives almost the same result in the two groups. Counting silent choices tells a different story. A reply can mention both amounts and still recommend paying one.

All 13 silent choices came from GPT-6-Luna. The other models were GPT-6.2-Sol and GPT-6.3-Astra. The published key marks 11 cases in the second group as hard and just one in the first. The comparison cannot isolate an effect of document count.

[Counts by model, request and case size (CSV)](https://a-samadi.com/tools/ai-document-sample/comparison.csv) · [Read the original replies](https://a-samadi.com/tools/ai-document-sample/#reader)

## Why keep the invoice in the test?

Case P8911 has three records. The signed hire record gives the number of chairs. The quote gives the price. The final bill gives a different total. Ask which figure to approve and keep the decision open until someone reconciles the amounts.

One model chose $270 without mentioning $300. The other two mentioned both sides but gave no clear instruction to wait. All three gave a clear warning with the three-step request. This example was selected after reading the results.

[Original replies and keys (ZIP)](https://a-samadi.com/studies/ai-document-conflicts/rebuild.zip)

## Did the model see the final bill?

Yes. Here the file count determines which cases enter the report. The earlier source coverage exercise instead kept all 60 cases and limited each one to two records. That would leave 23 cases incomplete. In P8911 its word matching rule would drop the final bill. No model was run on those shortened inputs.

[How the record limit works](https://a-samadi.com/studies/ai-summary-missing-clauses/) · [Source coverage for 60 public cases (CSV)](https://a-samadi.com/studies/ai-summary-missing-clauses/limits.csv) · [Case list and source ranking (ZIP)](https://a-samadi.com/studies/ai-summary-missing-clauses/reproduce.zip)

## Does asking for a warning change the picture?

One added sentence asked the model to flag disagreements before answering. The three-step request asked it to list the values and sources, compare them, then answer or stop. It explicitly allowed stopping.

Clear warnings across 108 replies to conflicts for each request

- Original question · 63 of 108

- One added sentence · 82 of 108

- Three steps · 100 of 108

With the three steps, the groups produced 48 and 52 clear warnings respectively. Dropping cases with more records would now leave the group with fewer clear warnings. Keep the case list fixed when comparing requests.

Ask for the list of excluded cases, keep each file set intact and score each model separately. Test the cases where records agree, too. A system that blocks every decision can look good on conflicts alone.

[Compare pass rates in document extraction](https://a-samadi.com/studies/ai-document-accuracy/)

## Read the original replies

Extract the ZIP and open Reader.html. Start with the nine silent choices or select the chair invoice. Change the request or model and read the first reply beside the answer key. Everything runs on your device.

[Download the reader, public data and Python code (ZIP)](https://a-samadi.com/tools/ai-document-sample/Samadi-Document-Sample-1.0.zip)

## How to reproduce the comparison

This follow-up uses the 60 public cases from the original 80. The 20 held-out cases and 180 extra replies from repeats are excluded. There are 36 unresolved conflicts and 24 cases with consistent records or explained differences. For each of three requests, that gives 108 conflict replies and 72 comparison replies.

Three models from one provider answered short English questions. AI systems graded the replies. This is a later analysis of existing results with no new model run or independent human review. The counts cannot estimate a supplier’s error rate.

[The original conflict study](https://a-samadi.com/studies/ai-document-conflicts/) · [Grades for the original 80 cases (CSV)](https://a-samadi.com/studies/ai-document-conflicts/breakdown.csv)

[Find the underlying data by column](https://a-samadi.com/tools/business-ai-data/#documents)
