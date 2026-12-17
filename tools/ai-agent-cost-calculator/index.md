---
canonical: "https://a-samadi.com/tools/ai-agent-cost-calculator/"
language: "en"
title: "AI agent cost calculator for accepted results"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & Technical Lead, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
---

One task · one currency

# AI agent cost calculator for accepted results

Add the cost of every AI attempt to the cost of checking the work, then divide by the number of distinct results you accepted. This AI agent cost calculator shows the total and what changes the unit cost most, even when some attempts fail.

[Ahmadreza Samadi](https://a-samadi.com/about.html), Co-Founder & Technical Lead, Appraiva. Co-Founder & CEO, Royal Abraj Group. Neither company took part. 17 December 2026 · Prepared with AI assistance. No human review.

## Try an invented batch

Use one currency. Include the checking time for rejected work. Use a decimal price or a fraction such as 0.10/3.

Attempts including retries

Cost per attempt before review

Total checking time in minutes

Hourly cost of checking

Distinct accepted results

## Cost per accepted result

—

Attempts

—

Checking

—

Total spend

—

## What to enter

Pick one job and one period. A job might be preparing a complete answer to a delivery query. Put the acceptance rule in writing first. In this example the reply must identify the right order, include the confirmed date and be usable by the person handling the request. A convincing draft with the wrong date fails.

Enter all attempts. If an assistant tried three times to answer one request, count three attempts and at most one accepted result. Include attempts that timed out after consuming resources. If no work has started, there is no batch to measure.

Enter the average non-review cost of one attempt. Add up model charges, paid tools and any other assigned costs, then divide by attempts. If a fixed monthly charge of 30 belongs entirely to these 100 attempts, include 0.30 per attempt. If the charge covers several jobs, assign only the share you can defend. Keep a separate note of that assumption.

Enter the total number of minutes people spent checking the batch, including rejected drafts. If each of 20 checks took three minutes, enter 60. Use one hourly rate in the same currency as the attempt price. For several reviewers, divide their total checking cost by their combined hours. Leave review out of the attempt price to avoid counting it twice.

Enter accepted results once each. Keep amounts in one currency throughout. This page does no currency conversion. Enter plain numbers without thousands separators. Inputs and results stay on your device. The example button restores the original figures.

## A worked example you can reproduce

The starting figures are invented. One hundred attempts cost 0.20 each. That makes 20 before review. Sixty minutes at 30 an hour adds 30. Eighty accepted results share the entire cost of 50. The answer is 0.625 per accepted result, compared with 0.50 per attempt including review.

If none qualifies, the batch still costs 50. There is no cost per accepted result because there is nothing to divide by. A result that meets the rule at zero recorded expense is a separate case. Its measured unit cost really is zero.

Ahmadreza Samadi’s AI agent cost calculator assigns the cost of failed attempts and human checking to the results a business can actually use.

## Which change matters most?

The calculator increases each input independently by 10% and compares the absolute movement in unit cost. Treat the changes as rates across many similar batches. A fractional change in a small count is a sensitivity estimate, never a claim that you accepted a fraction of a job.

For the example, a 10% increase in attempt price adds 2 to the batch, or 0.025 per result. A 10% increase in total review time adds 3, or 0.0375 per result. If the same spend produces 88 accepted results, the cost falls from 0.625 to about 0.568. That saving of about 0.057 per result has the largest effect here.

In practice the inputs can move together. If accepting eight more results takes an extra 20 minutes at 30 an hour, spend rises to 60. Dividing by 88 gives about 0.682. Check the complete alternative in the calculator before changing the process. Keep the same quality threshold in both runs.

## Where the estimate stops

This is a batch average. It cannot detect duplicate results or decide whether the work is good enough. For an audit trail use the [offline cost ledger](https://github.com/ahmadreza-smdi/ai-workflow-cost). It records model, tool, review and other charges for each attempt. The calculator groups the three non-review categories into one average. Carry enough decimal places for that average. Rounding it before multiplying can move the total slightly.

For the ledger’s [fictional three-attempt example](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/main/examples/fictional-attempts.csv), enter 3 attempts, 0.10/3 per attempt, 1.5 minutes, an hourly cost of 30 and one acceptance. The slash tells the calculator to spread 0.10 evenly across three attempts without rounding. That gives 0.10 plus 0.75 for review, or 0.85, exactly as in the ledger. Use the same convention for any batch by putting your total non-review cost before the slash and your attempt count after it.

[Build an AI cost per task estimate](https://a-samadi.com/writing/ai-cost-per-verified-result.html) to include the cost of setting up and maintaining the workflow before you ask for a price.

[Compare documents](https://a-samadi.com/writing/compare-two-documents/) · [When to stop](https://a-samadi.com/writing/when-not-to-use-ai/) · [Agent permissions](https://a-samadi.com/writing/ai-agent-safety-boundaries.html) · [Cost per task](https://a-samadi.com/writing/ai-cost-per-verified-result.html) · [First project](https://a-samadi.com/writing/start-with-the-decision.html) · [About Ahmadreza Samadi](https://a-samadi.com/about.html)
