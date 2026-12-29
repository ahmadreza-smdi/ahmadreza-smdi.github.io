---
canonical: "https://a-samadi.com/tools/ai-duplicate-charges/"
language: "en"
title: "Did you count the same AI cost twice? | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/tools/ai-duplicate-charges/#tool", "dateModified": "2026-12-29T23:32:21+03:30"}]
---

# Did you count the same AI cost twice?

Both AI plans produced three accepted quotes. The report says 68 cents per quote for A and 62 for B. But five lines in A might repeat costs already in the total.

In this fictional example, 6 of 10 pairs of confirmed duplicates prove A costs less. Any three confirmed duplicates settle the choice.

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Prepared with AI assistance. No independent review.

[Calculate your cost per successful task](https://a-samadi.com/tools/ai-duplicate-charges/#calculator) · [Check all 32 rows (CSV)](https://a-samadi.com/tools/ai-duplicate-charges/checks.csv)

## Before checking the report

Plan A · 68 cents per accepted quote

Plan B · 62 cents per accepted quote

## After checking all five lines

Plan A · 50 cents per accepted quote

Plan B · 62 cents per accepted quote

## What did the agent summary repeat?

An agent drafted four quotes. A reviewer rejected the second and accepted its retry. The fourth never passed. Keep the failed work and review time in the bill.

For the first quote, two model calls cost 7.2 and 10.8 cents. An OpenTelemetry agent summary repeats the same usage. Adding all three lines charges 36 cents for 18 cents of work.

Only A includes summary costs in this report. These are invented prices and traces. The mistake is in our report. We have no evidence of a provider billing twice.

[Inspect the original traces and prices](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/otel-v1.0.0/otel/README.md) · [OpenTelemetry guidance on counting tokens](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/README.md#how-to-aggregate-token-usage)

## Which two charges should you check first?

A starts at 204 cents and B at 186. Because both have three accepted quotes, confirmed duplicates in A must exceed 18 cents to prove A is cheaper.

Check the 18-cent summary first. Removing it puts A level with B at worst. Confirm any other duplicate and A wins on cost. Two 9-cent lines alone still allow a tie.

See the five possible duplicates

The five summaries cover separate attempts. Their values in cents are 18, 7.7, 10.3, 9 and 9. The 7.7 and 10.3 belong to the first attempt and retry of the second quote.

Of the 10 possible pairs, 6 settle the choice, 2 leave a tie possible and 2 leave both plans in contention. These counts describe the example. They are not probabilities. [Check all 32 rows (CSV)](https://a-samadi.com/tools/ai-duplicate-charges/checks.csv)

## Calculate your cost per successful task

Compare your own reports in one currency. For each plan enter the reported total, accepted tasks, confirmed duplicates and the amount still in question. Keep the last two amounts separate.

[Download the offline calculator and data (ZIP)](https://a-samadi.com/tools/ai-duplicate-charges/Samadi-Duplicate-Charges-1.0.zip)

Extract the ZIP and open Compare.html. You can enter totals without sharing task records. The calculator also works in Persian and Arabic.

## When can you decide?

Subtract confirmed duplicates from each total. For a lower bound, subtract every remaining suspect charge too. Divide both limits by the accepted task count for that plan.

Only name a cheaper plan when its highest possible cost per accepted task is below the other plan’s lowest. Use the same task set and acceptance rule. A zero count leaves the unit cost undefined.

The calculation assumes fixed acceptance counts, separate charges and no missing fees. Verify the whole report before payment, even if you can already rank the plans.

[After removing duplicate charges, compare a monthly AI API plan with paying per request.](https://a-samadi.com/tools/ai-api-cost-calculator/)

[Download the two original reports and code](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/tag/otel-v1.0.0) · [Which retry costs belong in the total?](https://a-samadi.com/studies/ai-retry-cost/#review)
