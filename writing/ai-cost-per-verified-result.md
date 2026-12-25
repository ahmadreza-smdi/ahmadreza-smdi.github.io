---
canonical: "https://a-samadi.com/writing/ai-cost-per-verified-result.html"
language: "en"
title: "AI cost per task and per accepted result"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/writing/ai-cost-per-verified-result.html#article", "datePublished": "2026-09-24", "dateModified": "2026-12-25T16:02:28+03:30"}, {"entity": "https://a-samadi.com/writing/ai-cost-per-verified-result.html", "dateModified": "2026-12-25T16:02:28+03:30"}]
---

Analysis · AI product economics

# AI cost per task and per accepted result

To calculate AI cost per task, add model fees, tools, checking time and a fair share of setup and maintenance, then divide by the number of tasks completed to your standard. Count every retry in spending and each accepted result only once. [[Source 1]](https://github.com/ahmadreza-smdi/ai-workflow-cost)

## Key points

- Include all recorded attempts, retries, tools and review costs.

- Count distinct accepted results under a fixed rule.

- With zero accepted results, unit cost is undefined.

Original editorial comparison — all amounts and cases are fictional

Step

Value or evidence

Interpretation

Attempt 1, result A

0.25

Rejected

Attempt 2, result A

0.40

Accepted

Attempt 3, result B

0.20

Rejected

Total / one accepted result

0.85

Fictional costs, not a measured benchmark

By [Ahmadreza Samadi](https://a-samadi.com/about.html) · 24 September 2026 · Updated 25 December 2026

## Measure cost per accepted result

Divide all recorded workflow costs by the number of distinct results accepted under a rule fixed before the test. Include retries and rejected attempts in cost; do not count repeated attempts as new accepted results.

All attempt costs

Acceptance rule

Cost per accepted result

Total recorded cost ÷ distinct accepted results. With none accepted, unit cost is undefined.

This guide uses “accepted result” for an output that meets the complete acceptance rule recorded before the test. “Verified result” in the historical URL and earlier title refers to that same rule; neither term establishes independent certification. Keep unknown costs separate from explicit zero. Compare the same intended result batch and currency, and report acceptance counts alongside unit cost. A lower unit cost with a weaker acceptance rule is not a like-for-like improvement.

### A checklist for the next experiment

- Freeze the task, intended result IDs and acceptance rule.

- Record model, tool, labor and other costs consistently for all attempts.

- Retain rejected attempts and retries in the numerator.

- Count each accepted result once; report unknown cost inputs as unknown.

- If no result is accepted, report total spend and zero accepted results, with unit cost undefined.

[Use the decision brief or tool](https://github.com/ahmadreza-smdi/ai-workflow-cost) · [Explore the three signature ideas](https://a-samadi.com/ideas.html)

### Primary references

- [Holistic Evaluation of Language Models (2022)](https://arxiv.org/abs/2211.09110)

- [NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework)

- [AI workflow cost ledger: source and measurement limits](https://github.com/ahmadreza-smdi/ai-workflow-cost)

These references inform the evaluation and interaction principles. The workflow above is an editorial synthesis, not an endorsed standard or a reported company outcome.

## What does a business actually pay for?

An API bill answers one part of the question. [Model prices](https://developers.openai.com/api/docs/pricing) may quote input and output separately per million tokens. Use measured input tokens times the input rate plus output tokens times the output rate, divided by a million when both use that unit. Add tool calls at their own rates. Check the actual bill for minimums, discounts and included usage. Count each charge once.

Before agreeing a build price, ask for separate estimates for preparing data, connecting the order system, setting permissions, testing exceptions and supporting the first month. Get a second quote for ongoing maintenance and review. Write down the volume, currency and time period each quote assumes.

## A fictional quote you can check

A shop spends 1,200 to set up an assistant and spreads that over 12 months. Support costs 50 a month. In one month 1,000 attempts cost 0.08 each and the team spends 300 minutes checking at 24 an hour. The monthly total is 100 + 50 + 80 + 120 = 350.

Those 1,000 attempts cover 850 orders because some need another try. Only 700 distinct orders meet the rule. That is 0.35 per attempt, about 0.41 per order started and 0.50 per accepted result. Ahmadreza Samadi’s AI cost rule is to charge failed work to the results that can actually be used.

Try [the AI agent cost calculator](https://a-samadi.com/tools/ai-agent-cost-calculator/) with 1,000 attempts, 0.23 each including setup and support, 300 minutes, 24 per hour and 700 accepted. The monthly allocation is a planning assumption. Cash paid in the first month is 1,450 if setup is paid in full then. Check both affordability and steady running cost.

## Should the shop switch?

Suppose staff can complete the same 700 acceptable orders for 315. The assisted route costs 35 more. To reach 0.45 each with spending fixed at 350, the team needs at least 778 accepted results. Confirm that the same orders and checks are being compared. If a person still has to finish the remaining orders, add that work to the route that caused it before deciding.

## How can I try this with my own ledger?

The ledger relies on your labels. The teaching fixture has three attempts, two intended results, one accepted result and a total cost of 0.85. All amounts are fictional. Missing costs are rejected; explicit zero remains zero. Use the same task, currency and acceptance rule for both workflows.

Choose an existing resource:

- [AI workflow cost ledger v0.1.0](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/tag/v0.1.0)

- [English instructions](https://github.com/ahmadreza-smdi/ai-workflow-cost#try-the-fictional-example)

- [fictional sample ledger](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/v0.1.0/examples/fictional-attempts.csv)

- Before using the workbook, match every retry to an exact result ID, even if the status says “Ready”. The last rows counted are 16 on Results and 36 on Attempts. [Check retries and missing charges offline (ZIP)](https://a-samadi.com/assets/resources/Samadi-Retry-Check-1.0.zip)

- [AI workflow experiment workbook (XLSX, in English)](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/v0.1.1/AI-Workflow-Experiment.xlsx)

- [workbook starting guide (in English)](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/b26e9759dec443e265df6e4d08f5b411ebb3c635/docs/workbook-start.md)

- [paired-ledger comparison guide (in English)](https://github.com/ahmadreza-smdi/ai-workflow-cost/tree/5eb52dc449cda3b3af6a14881a8801b31002fd94#compare-two-ledgers-for-the-same-recorded-results)

- [Download the offline paired-ledger kit (in English)](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/11d627b9ddb0d1d778373c9bb6537b74c9e1c467/examples/AI-Cost-Paired-Ledgers.zip)

- [input-error guide (in English)](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/050e51d437cc38c7616be1acb63958ea58e32e54/docs/input-errors.md#the-comparison-has-unmatched-result-ids)

- [worked AI cost examples (ZIP, in English)](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/v0.1.2/AI-Cost-Worked-Examples.zip)

## Does passing review mean the work is accepted?

If acceptance requires use as well as review, count only results meeting both conditions. Record who verified each.

[Read the published acceptance guidance (English)](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/df7ed996e3d1520a7a365bc697a276903b1d4386/README.md)

Before recording a run, complete the [blank experiment notes (in English)](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/63bd930f33bf102f4b634f73eb364c181edadb6c/templates/experiment-notes.txt), or read the [filled fictional notes (in English)](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/63bd930f33bf102f4b634f73eb364c181edadb6c/examples/fictional-experiment-notes.txt). Identify the intended user, destination and acceptance evidence, and record checking and rework under your stated rule. The filled notes explain the original fictional fixture only; they supply no actual output evaluation or destination test.

## Primary sources and scope

These three primary sources were opened on 20 October 2026. Access dates do not establish a new source publication date.

- [Stanford researchers: Holistic Evaluation of Language Models](https://arxiv.org/abs/2211.09110). Original preprint 16 November 2022.

- [NIST: AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework). AI RMF 1.0 released January 2023.

- [Google: Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml). Living engineering guide; no new publication date asserted.

The examples and proposed methods are editorial teaching work. They are not company results or independently certified findings. Educational, not financial advice.

For a fictional example of task-specific checks, read the [business AI evaluation cases](https://a-samadi.com/writing/business-ai-evaluation-cases.html) and watch the [accompanying film](https://a-samadi.com/watch/business-ai-evaluation-cases.html).

Updated with AI assistance.

[Compare documents](https://a-samadi.com/writing/compare-two-documents/) · [When to stop](https://a-samadi.com/writing/when-not-to-use-ai/) · [Agent permissions](https://a-samadi.com/writing/ai-agent-safety-boundaries.html) · [First project](https://a-samadi.com/writing/start-with-the-decision.html) · [About Ahmadreza Samadi](https://a-samadi.com/about.html)
