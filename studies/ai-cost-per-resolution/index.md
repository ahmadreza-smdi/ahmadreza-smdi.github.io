---
canonical: "https://a-samadi.com/studies/ai-cost-per-resolution/"
language: "en"
title: "AI support cost per resolved ticket | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/studies/ai-cost-per-resolution/#page", "datePublished": "2026-12-29T02:04:44+03:30", "dateModified": "2026-12-29T16:57:26+03:30"}]
---

AI support · Fictional trial

# How many repeat requests would change your choice?

Two AI support teams handle the same 12 property issues. Plan A costs $56 and B costs $72. Three fixes in A still need follow-up. If two of those issues come back, B costs less per fix that lasts seven days.

[Check the tickets](https://a-samadi.com/studies/ai-cost-per-resolution/#results) [Finish all 12](https://a-samadi.com/studies/ai-cost-per-resolution/#finish) [Try your numbers](https://a-samadi.com/studies/ai-cost-per-resolution/#next) [Cite this example](https://a-samadi.com/studies/ai-cost-per-resolution/#cite)

[Ahmadreza Samadi](https://a-samadi.com/about.html) · AI-assisted analysis and writing

Cost per qualifying fix in US dollars

| Extra returns in A | Plan A | Plan B |
| --- | --- | --- |
| 0 | 7.00 | 8.00 |
| 1 | 8.00 | 8.00 |
| 2 | 9.33 | 8.00 |
| 3 | 11.20 | 8.00 |

One return ties the plans at $8. A second puts B ahead.

## Which tickets count as resolved?

A listing shows the wrong roof photo. An agent replaces it. Check the listing itself. If the photo switches back and the owner reports it in a new ticket, count that against the original fix.

I count a fix once if the record shows the correction and no request about that issue arrives in the next 168 hours. A return exactly at hour 168 counts against it. Silence alone cannot establish that the agent did the work.

At hour 360, when new fixes stop

| Of the same 12 issues | A | B |
| --- | --- | --- |
| Seven days clear | 5 | 9 |
| Returned | 1 | 1 |
| Still waiting | 3 | 0 |
| No recorded fix | 3 | 2 |

Each fixed fee covers the whole batch, including checks, failed work and follow-up. Neither price changes when a ticket returns.

## Can you decide before all seven days pass?

Divide the full fee by the number of fixes that meet the rule. B has nine, so each costs $8. A needs seven to tie and eight to win. It has five so far and three still under observation.

What happened to the three open checks in A?

| Issue | Fixed at hour | Returned at hour |
| --- | --- | --- |
| T07 | 264 | 408 |
| T08 | 312 | 480 |
| T09 | 348 | None by 516 |

At hour 408, a linked request about T07 removes A’s chance to win. At hour 480, T08 reopens exactly 168 hours after its fix. Even if T09 stays clear, A can now finish with at most six. B already wins on this measure.

### What if you miss one linked ticket?

T09 reaches seven days at hour 516. A finishes at $56 ÷ 6, about $9.33. B finishes at $72 ÷ 9, or $8. Ignoring just the new ticket for T07 would incorrectly turn that result into a tie.

## Which AI support plan costs less to resolve every ticket?

B costs less per confirmed fix in this fictional trial. To finish all 12 issues, A costs $8 less if T04 needs the $12 fix. Move that price to T07 and B costs $6 less. The other six quotes stay at $5 each.

At hour 516, A still needs T06, T07, T08 and T10. B still needs T04. Both need T11 and T12. Ask for the issue ID beside each quote. The average is $6 in every row.

Total cost for 12 fixes in US dollars

| $12 issue | A | B |
| --- | --- | --- |
| T04 | 86 | 94 |
| T06, T07, T08, T10 | 93 | 87 |
| T11, T12 | 93 | 94 |

Add each plan’s remaining work to its trial fee. Assume a separate team starts after the trial, charges the same price per issue under either plan and passes the seven-day check at no further cost.

If every fix has one flat price, A needs three more fixes but starts $16 cheaper. At $5.33 per fix, A saves one cent. At $5.34, B saves two cents.

[Compare completion costs offline (ZIP)](https://a-samadi.com/studies/ai-cost-per-resolution/Samadi-Finish-Tickets-1.0.zip) · [All seven quotes by issue (CSV, US cents)](https://a-samadi.com/studies/ai-cost-per-resolution/seven-quotes.csv)

Extract the ZIP and open Compare.html to change prices. For your own list of issues, start with the separate four-case example. [Match unfinished cases to quotes on GitHub](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/completion-cost-v1.0.0/examples/completion/README.md)

## Test your own two quotes

Compare the same issues under one rule. Choose the follow-up period before the trial. Link new requests to the original issue and check disputed links by hand. Keep each issue in just one category.

Use the calculator only when both batch prices are fixed and plan B has no pending checks. With no qualifying fixes the unit cost is undefined.

[Download calculator, data and tests (ZIP)](https://a-samadi.com/studies/ai-cost-per-resolution/Samadi-Ticket-Cost-1.0.zip)

Extract the ZIP and open English.html. Change the price or the number of cases. The calculation runs offline.

### What if both plans still have fixes awaiting confirmation?

Compare the highest possible cost per fix in one plan with the lowest in the other. In a separate fictional test, A has five confirmed fixes for a $56 batch and B has eight confirmed fixes. Each has one left to check. At $74.66 B wins in all four cases. At $74.67 A can win, even though both unit costs can round to $9.33. [Check the four outcomes on GitHub](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/resolution-cost-v1.0.0/examples/resolution/README.md)

[If the cost report itself is in doubt, compare the possible cost per accepted result for each plan.](https://a-samadi.com/tools/ai-duplicate-charges/#calculator)

These two plans have fixed fees. If a supplier charges separately for each retry, check which handoffs the extra attempts actually avoid. [When is an AI retry cheaper than a human handoff?](https://a-samadi.com/studies/ai-retry-cost/)

## How to check the arithmetic

Ahmadreza Samadi compares two fictional AI support offers on the same 12 issues. Two repeat requests reverse the initial cost advantage. [All 24 records (CSV)](https://a-samadi.com/studies/ai-cost-per-resolution/tickets.csv)

Why can a second return settle it?

The best A could do initially was eight. After two returns the maximum falls to six. Seven would be needed for $8 per fix. That gap cannot close because no new fixes enter after hour 360.

For each row, subtract the fix hour from the first repeat hour. Count a gap of up to 168 hours as a return. A blank fix earns no credit. A blank repeat needs the full observation period.

Zendesk explains why a customer may open a related ticket after closure. [Ticket lifecycle](https://support.zendesk.com/hc/en-us/articles/8263915942938-About-the-ticket-lifecycle-and-ticket-statuses)

Worksi discusses waiting for follow-up before counting a resolution. The prices and decision test here are my own example. [Worksi’s reporting example](https://blog.worksi.ai/ai-support-cost-per-resolved-ticket).

Seven days is an example rule. These invented cases measure neither customer satisfaction nor actual supplier performance.

### Cite this example

Ahmadreza Samadi (2026). [AI support cost per resolved ticket](https://a-samadi.com/studies/ai-cost-per-resolution/) · [RIS](https://a-samadi.com/studies/ai-cost-per-resolution/samadi-ai-cost-per-resolution-en.ris)

AI assisted with the example, code, writing and translation. No independent review.

## Related tools and studies

[Cost per accepted result](https://a-samadi.com/tools/ai-agent-cost-calculator/) · [Business AI studies](https://a-samadi.com/studies/business-ai/)
