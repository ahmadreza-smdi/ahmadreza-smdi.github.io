---
canonical: "https://a-samadi.com/tools/ai-tool-error-rate/"
language: "en"
title: "AI agent tool error rate calculator | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/tools/ai-tool-error-rate/#tool", "dateModified": "2026-12-29T21:36:05+03:30"}]
---

# AI agent tool error rate calculator

How many conversations need a second look if a tool reports an error 280 times?

In 1,824 simulated retail runs, 280 of 2,757 order change calls returned an error (10.2%). Of the 1,607 runs that requested a change, 236 had at least one such reply (14.7%).

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Prepared with AI assistance. No independent review.

## Why do the six rows add up to 243 runs with errors?

Seven runs had errors on two different kinds of change. Count each of those runs once across all six kinds and the total falls from 243 to 236.

| Change | Errors / calls | Flagged runs / runs with calls |
| --- | --- | --- |
| Exchange | 113 / 619 (18.3%) | 107 / 499 (21.4%) |
| Change items | 92 / 649 (14.2%) | 67 / 556 (12.1%) |
| Return | 69 / 719 (9.6%) | 64 / 524 (12.2%) |
| Cancel | 1 / 434 (0.2%) | 1 / 329 (0.3%) |
| Change address | 3 / 318 (0.9%) | 2 / 263 (0.8%) |
| Change payment | 2 / 18 (11.1%) | 2 / 18 (11.1%) |
| All order changes | 280 / 2757 (10.2%) | 236 / 1607 (14.7%) |

Only 18 calls changed the payment method. One more error in those same 18 calls would move the rate from 11.1% to 16.7%. The mix of tasks differs by action.

[Get all counts and rates (CSV)](https://a-samadi.com/tools/ai-tool-error-rate/rates.csv) · [Read the study of passing runs](https://github.com/ahmadreza-smdi/ai-decision-check/blob/tool-errors-v1.0.0/tool-errors/README.md)

## How do I calculate the tool error rate?

For a call rate, divide error replies by calls. For a review queue, group calls by run ID and count each run with an error once. Divide by the runs that used the tool. Exclude the 217 runs with no order change in this example.

The June 2025 τ²-bench retail archive repeats 114 simulated tasks four times for each of four configurations. The calculation covers six order changes. Of the 236 flagged runs, 131 passed the task. This test does not measure customer harm or production reliability.

[Budget time to review failures and tool errors together](https://a-samadi.com/studies/ai-time-savings/#tool-errors) · [Open the study and its sources](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/tool-errors-v1.0.0)

## Check the numbers

[Download the offline calculator, code and data (ZIP)](https://a-samadi.com/tools/ai-tool-error-rate/Samadi-Tool-Rates-1.0.zip) · [Cite the underlying analysis (RIS)](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/tool-errors-v1.0.0/Samadi-Tool-Errors.ris)
