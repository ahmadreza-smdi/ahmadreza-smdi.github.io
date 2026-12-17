---
canonical: "https://a-samadi.com/writing/structured-output-source-checks.html"
language: "en"
title: "How to verify structured AI output against the source"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & Technical Lead, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/writing/structured-output-source-checks.html#article", "datePublished": "2026-11-03T19:07:36+03:30", "dateModified": "2026-12-17T14:55:59+03:30"}, {"entity": "https://a-samadi.com/writing/structured-output-source-checks.html", "dateModified": "2026-12-17T14:55:59+03:30"}, {"entity": "https://a-samadi.com/assets/writing/structured-output-source-checks/film.mp4#video", "uploadDate": "2026-10-30T21:00:23+03:30"}]
---

# How to verify structured AI output against the source

To verify structured AI output, check each field against the original record and the rule for using it. A valid format can carry a date that nobody promised.

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 2026-11-03 · Updated 17 December 2026

Original English animated explainer with synthetic-voice narration, English captions and the AS+a-samadi.com watermark. Noor, the studio, the supplier quote and the unsupported delivery date are fictional teaching devices, not a product demonstration or a measured model failure. Schema adherence is not a guarantee of factual accuracy; source and business-rule checks remain separate. Features, refusals and incomplete outputs require handling in the actual system.

## The situation

Noor, a fictional business owner, receives a neatly organised extraction from a document. Every field fits the form. One value has no support in the source. A tidy shape and a true statement are different checks.

## What the source supports

OpenAI documents Structured Outputs as a feature that makes model responses adhere to a supplied JSON Schema, using a supported subset of JSON Schema. It also states that outputs can still contain mistakes and that refusals or incomplete responses need handling. Support and schema constraints vary. [[OASTRUCT]](https://developers.openai.com/api/docs/guides/structured-outputs)

## Practical questions

Our original three gates are format → source → business rule. First check that the response completed in the expected form. Then match each important value to the actual document. Finally check the business requirement separately. Make room for unknown or missing data instead of forcing a guess into a required answer.

## Limits and disclosure

Noor pauses the unsupported value for review. This fictional resolution illustrates a control; it is not a tested application or a claim that schema enforcement certifies facts. No actual document, benchmark or accuracy result is represented. This explainer was prepared with machine assistance and source checks.

## About the author

Ahmadreza Samadi — https://a-samadi.com

## What goes in an unsupported field?

In this invented quote the supplier says that delivery usually takes five working days. The order has no confirmed start date. If the software requires a calendar date, a plausible Friday can pass validation and still be false. Give the form a way to say “awaiting confirmation” and route the missing value to purchasing. Ahmadreza Samadi’s check for a structured AI response is to validate the format, find the evidence and apply the rule, in that order.

[When to stop a workplace AI decision](https://a-samadi.com/writing/when-not-to-use-ai/)

Revised 17 December 2026 with AI assistance.

## Sources

- [OASTRUCT](https://developers.openai.com/api/docs/guides/structured-outputs)

[Watch the hotel quote and version check](https://a-samadi.com/watch/rag-check-business-records.html) · [Check the evidence behind a document claim](https://a-samadi.com/writing/ai-document-review-claim-evidence-checklist.html)
