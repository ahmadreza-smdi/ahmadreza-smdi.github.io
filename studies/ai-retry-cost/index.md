---
canonical: "https://a-samadi.com/studies/ai-retry-cost/"
language: "en"
title: "AI retry cost vs human handoff | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/studies/ai-retry-cost/#page", "datePublished": "2026-12-29T04:00:30+03:30", "dateModified": "2026-12-30T13:28:35+03:30"}]
---

AI support · Fictional example

# When do AI retries cost less than a human handoff?

An AI agent fixes 10 of 75 failed requests on its second try. Did that save money? In this example, only if at least three of the ten would have cost $16 each to finish by hand.

[Follow the bill](https://a-samadi.com/studies/ai-retry-cost/#results) [Include review time](https://a-samadi.com/studies/ai-retry-cost/#review) [Which tasks to retry](https://a-samadi.com/studies/ai-retry-cost/#routing) [Check the ten fixes](https://a-samadi.com/studies/ai-retry-cost/#verified) [Check task IDs](https://a-samadi.com/studies/ai-retry-cost/#pairing) [Try your costs](https://a-samadi.com/studies/ai-retry-cost/#next) [Cite this example](https://a-samadi.com/studies/ai-retry-cost/#cite)

[Ahmadreza Samadi](https://a-samadi.com/about.html) · AI-assisted analysis and writing

Ten fixes in every row, amounts in US dollars

| $16 fixes | Total bill | Change |
| --- | --- | --- |
| 0 | 635 | 35 more |
| 2 | 611 | 11 more |
| 3 | 599 | 1 less |
| 10 | 515 | 85 less |

Sending all 75 straight to people costs $600. One more expensive fix changes an $11 loss into a $1 saving.

## Which work did the second attempt replace?

Imagine a property support desk. A missing photo costs $4 for a clerk to restore. Fixing a floor plan attached to the wrong listing costs $16 because a specialist has to match two records. Classify requests before the retry.

Retry every failed request once at $1 each, including verification. People finish whatever remains at the original rate. The extra attempts cost $75 even if only ten work.

Immediate handoff in US dollars

| Work | Requests | Each | Bill |
| --- | --- | --- | --- |
| Photos | 50 | 4 | 200 |
| Floor plans | 25 | 16 | 400 |

The average handoff costs $8. Multiplying ten fixes by $8 suggests a $5 saving after the $75 fee. No possible mix of these ten fixes saves exactly $5.

## Why is the third floor plan decisive?

Ten photo fixes avoid $40 of work. Each floor plan fixed instead of a photo avoids another $12. To spend less, the work avoided must exceed the $75 retry bill.

The two cases either side of the threshold

| Plans fixed | Photos fixed | Work avoided ($) |
| --- | --- | --- |
| 2 | 8 | 64 |
| 3 | 7 | 76 |

With two plans and eight photos, the team avoids $64 and pays $75. With three plans and seven photos, it avoids $76. Ask the supplier to split the ten fixes by the human work each one removed.

## What does each accepted retry cost after human review?

Break the $75 retry bill into $60 for model and tool calls and 30 minutes of review at $30 an hour. Review costs $15. The cost per accepted result from these retries is $75 divided by 10, or $7.50. Include the 65 unsuccessful retries in the bill.

Three floor plans and seven photos avoid $76 of manual work. At 30 minutes the team saves $1. At 32 minutes the plans tie. At 33 minutes retrying costs $0.50 extra. The same ten requests passed each time.

This measures the extra cost of recovering a failed request. The first attempt is common to both plans and excluded. Count each recovered request once. If none pass, the total still counts and there is no cost per accepted result to report.

[Download the offline review cost calculator in three languages](https://a-samadi.com/studies/ai-retry-cost/Samadi-Retry-Review-1.0.zip) · [Check all 44 bills (CSV)](https://a-samadi.com/studies/ai-retry-cost/review-minutes.csv)

Extract the ZIP and open English.html. Enter total review minutes across all retries. Keep any review already billed by the supplier out of that total.

A retry is a new attempt. A summary can repeat a call already billed. [Check which charges to keep.](https://a-samadi.com/tools/ai-duplicate-charges/#record)

## Which failed requests should an AI agent retry?

In this fictional trial, a second attempt fixes 7 of 50 photos (14%) and 3 of 25 floor plans (12%). A corrected plan saves $16 of manual work. A photo saves $4. The lower success rate can still be the better buy.

Suppose choosing just one group costs $20 per batch. A retry costs $0.80 before review. Staff finish every skipped or unresolved request. Sending all 75 straight to staff costs $600.

Cost to finish all 75 requests in dollars, including the remaining manual work

| Minutes spent checking plans | Retry plans only | Retry photos only | Retry both |
| --- | --- | --- | --- |
| 6 | 595 | 644 | 599 |
| 14 | 599 | 640 | 599 |
| 24 | 604 | 635 | 599 |

Of 30 minutes spent reviewing all retries, suppose 6 went to floor plans. Retrying just the plans costs $595, saving $4 over retrying both groups. At 14 minutes the two options tie at $599. At 24 minutes plans alone cost $604.

Across 44 fictional bills, I tried all 1,089 ways to split review time in whole minutes. For 6 bills, no one option stayed cheapest across every split.

Record review time separately for each group, including failures. This comparison assumes you know the group before a retry and that its results and review time stay the same when tested alone.

[Download the offline calculator (ZIP)](https://raw.githubusercontent.com/ahmadreza-smdi/ai-workflow-cost/ceb675ba7c8a39012dd74d7ae68f6cf199bb875b/examples/retry-routing/Samadi-Retry-Routing-1.0.zip) · [All 1,089 cases (CSV)](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/ceb675ba7c8a39012dd74d7ae68f6cf199bb875b/examples/retry-routing/routing.csv) · [Method and code](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/ceb675ba7c8a39012dd74d7ae68f6cf199bb875b/examples/retry-routing/README.md)

To check the $7.50 per recovered request separately, enter 75 attempts at $0.80, 30 minutes at $30 an hour and 10 accepted results. [Check the cost per accepted result](https://a-samadi.com/tools/ai-agent-cost-calculator/)

## How many of the ten fixes do I need to verify?

In Ahmadreza Samadi’s fictional example, 3 verified floor plans prove the retries saved money. Alternatively, 8 verified photos prove the retries cost more. The ten fixes must be distinct and the retry bill must stay at $75.

Try each set of records. Would another check change which option costs less?

You verified three floor plans. What if all seven remaining fixes are photos?

The work avoided is worth at least $76. After the $75 bill, you save at least $1.

You verified eight photos. What if both remaining fixes are floor plans?

The work avoided is worth at most $64. Retrying costs at least $11 extra.

You verified two floor plans and seven photos. Can you decide?

Look up the last request. A photo means an extra $11. A floor plan means a $1 saving. Check the original request ID before counting the fix.

This settles the cost comparison only. Reconcile every charge before payment. The calculation excludes additional audit costs.

[Try your prices offline (ZIP, CSV)](https://a-samadi.com/studies/ai-retry-cost/Samadi-Retry-Review-Limits-1.0.zip) · [All 66 possible counts (JSON)](https://a-samadi.com/studies/ai-retry-cost/verified-retries.json)

Extract the ZIP and open Retry.html. Enter the costs of both kinds of work and the full retry bill, including failures and review time.

### Can the total be right when a retry is on the wrong order?

In a separate fictional workbook test by Ahmadreza Samadi, moving a $6.10 retry left the AI total at $18.40 and the cost per accepted result at $9.20. The cost attributed to the rejected order rose from $2.10 to $8.20.

The original workbook flagged 12 of 14 changes in an Artifact Tool recalculation. A check against a saved copy of the original attempt log found all 14. In practice, get the log from a separate source. Native Excel and Google Sheets were not tested.

[Check the order IDs](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/retry-reconciliation-v1.0.0/examples/retry-reconciliation/README.md) · [View the 14 tests (CSV)](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/retry-reconciliation-v1.0.0/observations.csv) · [Workbook and Python checker (ZIP)](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/retry-reconciliation-v1.0.0/Samadi-Retry-Reconciliation-1.0.zip)

## Can matching AI results by row turn a loss into a saving?

Yes. In Ahmadreza Samadi’s replay of two GPT-4.1 telecom trials from τ²-bench, matching by task ID found 7 successful retries. Matching by row suggested 22. The same 114 simulated tasks appeared in a different order.

Of 72 first failures, sending all to people at $8 each would cost $576. Retry each once at $1, then pay people for the rest. The correct bill is $592, or $16 extra. The wrong pairing gives $472, an apparent saving of $104.

Keep a stable ID for each task. Check for duplicates and missing tasks before matching. The prices and retry policy are illustrative. This analysis deliberately introduced the row error. It had no independent review.

[Compare two files offline (HTML)](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/retry-pairs-v1.0.0/Samadi-Retry-Pairs.html) · [Check 96 comparisons in cents (CSV)](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/retry-pairs-v1.0.0/Samadi-Retry-Pairs.csv) · [Read the method](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/retry-pairs-v1.0.0/examples/retry-pairs/README.md) · [Original benchmark](https://arxiv.org/abs/2506.07982)

## How much could your own team save?

Enter the number of failures in each price group, what a person would charge, the full retry cost per request and how many retries succeeded. Leave the last count blank to see the range. Enter the number of higher-cost fixes when you know it.

Count only work you can safely skip. Include mandatory checks in the retry fee. If staff costs stay fixed, you may free time without reducing the bill.

[Download the offline calculator, data and tests (ZIP)](https://a-samadi.com/studies/ai-retry-cost/Samadi-Retry-Handoffs-1.0.zip)

Extract the files and open English.html. Choose two or three expensive fixes, then try your own figures. The calculation runs on your device.

## How to check the result

This fictional example holds ten successes constant across 75 retries. Depending on which handoffs they replace, the same ten successes can cost $35 extra or save $85. [Check all eleven combinations (CSV)](https://a-samadi.com/studies/ai-retry-cost/handoffs.csv)

How do I find the lowest and highest bills?

Start with the immediate handoff bill. Add one checked retry for every failed task. Subtract the human charge for each recovered task. Both options have already paid for the first attempt, so leave it out of the comparison.

For the lowest bill, assign as many successes as possible to the expensive group. For the highest, fill the cheaper group first. Neither group can supply more fixes than it had failures. The range gives no probabilities.

Wei-Jung Huang’s preprint distinguishes average cost from the cost of each extra completion. Here I compare what it costs to retry with the specific handoffs avoided. [Read the preprint](https://arxiv.org/abs/2611.29133)

If every handoff has the same price, try the earlier calculator. [Single-price study and calculator](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/retry-cost-v1.0.0/examples/retry-cost/README.md)

These amounts are invented. The calculation assumes one safe retry, a reliable acceptance check and unchanged human prices for unresolved tasks.

### Cite this example

Ahmadreza Samadi (2026). [AI retry cost vs human handoff](https://a-samadi.com/studies/ai-retry-cost/) · [RIS](https://a-samadi.com/studies/ai-retry-cost/samadi-ai-retry-cost-en.ris)

Prepared with AI assistance. No independent review.

## Related comparisons

A different test kept the accepted tasks fixed and changed which run came first. [Why a $711 bill showed a saving and a $706 bill showed a loss in a telecom simulation](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/retry-evidence-v1.0.0/references/README.md)

[Cost per resolved ticket](https://a-samadi.com/studies/ai-cost-per-resolution/) · [Compare AI suppliers](https://a-samadi.com/studies/business-ai/)
