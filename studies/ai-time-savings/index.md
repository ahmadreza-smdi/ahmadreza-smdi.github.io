---
canonical: "https://a-samadi.com/studies/ai-time-savings/"
language: "en"
title: "Will AI time savings cut your bill? | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/studies/ai-time-savings/#page", "datePublished": "2026-12-29T01:04:09+03:30", "dateModified": "2026-12-30T16:02:13+03:30"}]
---

AI costs · Worked example

# If AI saves 26 minutes a day, will you spend less?

Check where the clock stops. When a supplier bills each started half hour, cutting a task from 86 minutes to 60 saves one charge. Cutting it from 87 to 61 saves nothing on that bill.

[Compare the bills](https://a-samadi.com/studies/ai-time-savings/#results) [Try your hours](https://a-samadi.com/studies/ai-time-savings/#next) [Cite this example](https://a-samadi.com/studies/ai-time-savings/#cite) [Why overtime can rise](https://a-samadi.com/studies/ai-time-savings/#overtime)

[Ahmadreza Samadi](https://a-samadi.com/about.html) · AI-assisted analysis and writing

Monthly cost in dollars, including AI

| Daily billing | Before | After |
| --- | --- | --- |
| Team A | 900 | 750 |
| Team B | 900 | 1035 |

Fictional example. Each team saves 520 minutes in 20 days. Team A spends $150 less per month. Team B spends $135 more. Setup is separate.

## Where did the 520 minutes go?

Suppose a contractor checks orders at $15 per started half hour, rounding up each day. The AI tool costs $150 a month including retries. Both teams check the same number of orders to the same standard. The minutes include checking the AI output and fixing errors.

Team A works 86 minutes each day before AI and 60 after. Team B goes from 87 to 61 on 19 days and from 67 to 41 on one day. Only that last day gets cheaper for Team B.

What each team pays for

| Over 20 days | A | B |
| --- | --- | --- |
| Minutes before | 1720 | 1720 |
| Minutes after | 1200 | 1200 |
| Half hours billed before | 60 | 60 |
| Half hours billed after | 40 | 59 |
| Service after ($) | 600 | 885 |
| AI fee ($) | 150 | 150 |

The service bill alone falls from $900 to $600 for A and from $900 to $885 for B. Add $150 to each new bill.

## How many charges cover the AI fee?

Ten fewer charges at $15 cover the $150 subscription exactly. There is nothing left to repay setup. With eleven fewer charges, $15 is left each month. A $300 setup fee takes 20 months to recover.

Recovering a $300 setup fee

| Charges removed | Monthly saving ($) | Months |
| --- | --- | --- |
| 10 | 0 | Never |
| 11 | 15 | 20 |
| 20 | 150 | 2 |

Team A still spends $150 more in month one after setup. It breaks even at the end of month two. Team B cannot recover setup from these bills. This assumes identical months and ignores financing costs.

### What if the supplier rounds once a month?

Now both teams go from 58 half hours to 40. The old bill is $870. The new one is $600 plus $150. Each team saves $120 a month and recovers $300 during month three. Ask for the rounding rule before you price a pilot.

## Check your own invoice

Take a paid invoice and reconstruct it from daily minutes first. If your calculation matches, replace the minutes with a trial at the same volume and quality. Include rejected work. Compare the money left after all recurring fees with the cost of switching.

A fixed salary can stay the same even if you free up hours. This calculation assumes a single rate with no minimum bill or included hours.

[Download the offline calculator, code and tests · ZIP](https://a-samadi.com/studies/ai-time-savings/Samadi-AI-Invoices-1.0.zip)

Extract the ZIP and open English.html. Enter the number of days, then minutes before and after per day. Use a new line for each pattern. The calculator works offline.

## Can AI save time and still increase overtime costs?

Yes. In Ahmadreza Samadi’s fictional example, AI cuts work from 18 to 16 hours, yet paid overtime rises from 2 to 3 hours. The team finishes early on the first day and works late on the second. Its deadlines prevent moving work between days.

Suppose the team has 8 hours available each day at the same fixed salary. Each extra hour costs $40. Before AI the team works 9 hours on each day and spends $80 on overtime. The AI fee is $30 for both days together. The work and quality standard stay the same. Hours include checking and correcting the results.

Cost for two days, excluding unchanged salaries

| Day 1 (h) | Day 2 (h) | Extra hours | Total ($) |
| --- | --- | --- | --- |
| 5 | 11 | 3 | 150 |
| 6 | 10 | 2 | 110 |
| 7 | 9 | 1 | 70 |
| 8 | 8 | 0 | 30 |

With 5 hours on day one and 11 on day two, overtime costs $120. Including AI, the team spends $150, up $70. Split the same 16 hours evenly and it spends only $30, down $50. Reversing the days gives the same cost in each case.

For a salaried team, first check which paid hours actually disappear. For each day, count only the hours above that day’s capacity. Multiply the reduction in those extra hours by the extra hourly cost and subtract the tool fee. If overtime stays the same, two hours saved still leave the team paying $30 more.

These seven whole-hour splits each total 16 hours, with 5 to 11 hours on either day. They illustrate a cost assumption. Use actual paid hours if pay rules differ.

[Compare the seven schedules (CSV)](https://a-samadi.com/studies/ai-time-savings/overtime.csv) · [Try the offline overtime calculator (ZIP)](https://a-samadi.com/studies/ai-time-savings/Samadi-AI-Overtime-1.0.zip)

Extract the ZIP and open Samadi-AI-Overtime.html. Change the hours or the price. All calculations stay on your device.

## Would two hours cover the reviews?

In a separate analysis, Ahmadreza Samadi counted change requests in 16 batches of 114 simulated retail conversations. At one minute per check, every batch fits a two-hour budget if a reviewer checks each conversation with changes once. None fits if the reviewer checks every request.

Review time per batch at one minute per check

| What gets a check | Minutes | Batches within two hours |
| --- | --- | --- |
| Conversation with changes | 95–106 | 16 |
| Order within a conversation | 136–159 | 0 |
| Each change request | 152–190 | 0 |
| Requests on successful runs only | 104–139 | 8 |

One conversation covered three orders and four requests. A report limited to successful runs makes 8 batches look manageable. Ask for the full log before estimating the bill. The time is hypothetical. Use the same conversations for each rule and keep all required approvals in your trial.

[Check the calculation and try a different review time](https://github.com/ahmadreza-smdi/ai-decision-check/blob/approval-workload-v1.0.0/approvals/README.md) · [June 2025 retail simulations on GitHub](https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final)

[Can one busy batch miss its deadline even when total hours look sufficient? Try the human review capacity calculator](https://a-samadi.com/tools/ai-review-capacity/#example)

## How long would it take to review failures and tool errors?

Ahmadreza Samadi found that 131 of 236 simulated retail runs with an error on an order change still passed. Reviewing only failed runs would skip those 131. At one minute per run, checking every failure and every run with a flagged reply would take 631 minutes.

Review time for 1824 simulated runs at one minute each

| Runs selected | Minutes | Runs with a flag included |
| --- | --- | --- |
| Failed the task | 500 | 105 |
| Had an order tool error | 236 | 236 |
| Either or both | 631 | 236 |

Why not add 500 and 236? The two lists share 105 runs. Join them by model, round and case, then count each run once. A tool can flag a request it correctly refused. The minute is an assumption. No reviewer was timed.

[Compare two passing runs](https://github.com/ahmadreza-smdi/ai-decision-check/blob/tool-errors-v1.0.0/tool-errors/README.md) · [Download data and the offline reader](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/tool-errors-v1.0.0)

[Calculate error rates by tool call and by run](https://a-samadi.com/tools/ai-tool-error-rate/)

## What can the average tell you?

Ahmadreza Samadi compares 20 fictional schedules that each cut work from 1,720 to 1,200 minutes. Under daily rounding, every reduction from 1 to 20 billed half hours is possible. [All 20 schedules in cents · CSV](https://a-samadi.com/studies/ai-time-savings/schedules.csv)

How to build all 20 schedules

Start each day between 61 and 90 whole minutes. At least one day must be 86 or less because the average is 86. Each day loses exactly 26 minutes, so at most one charge disappears per day.

Choose how many charges you want to remove. Add that number to 66 for the first day’s minutes. Use 86 minutes on one fewer day than the chosen number, then 87 on all remaining days. These schedules show what is possible. They give no odds.

Why 26 minutes? A UK government experiment with Microsoft 365 Copilot estimated this daily average from time ranges participants reported. The report used range midpoints and assigned 60 minutes to the highest group. [UK Government Digital Service, section 4.2](https://www.gov.uk/government/publications/microsoft-365-copilot-experiment-cross-government-findings-report/microsoft-365-copilot-experiment-cross-government-findings-report-html#time-savings)

For the distinction between time released and spending reduced, see the [UK Government Efficiency Framework, section 4.1](https://www.gov.uk/government/publications/the-government-efficiency-framework/the-government-efficiency-framework--2#efficiency-categories).

Only the 26-minute figure comes from the experiment. The prices and schedules are fictional. No company savings were measured.

### Cite this example

Ahmadreza Samadi (2026). [Will AI time savings cut your bill?](https://a-samadi.com/studies/ai-time-savings/) · [RIS](https://a-samadi.com/studies/ai-time-savings/samadi-ai-time-savings-en.ris)

AI assisted with the analysis, code, writing and translations. There has been no independent human review.

## Related tools and studies

Averages can also hide which supplier costs less. Given six $5 repair quotes and one $12 quote, ask which ticket needs the $12 repair. [Compare the cost of resolving all 12 support issues](https://a-samadi.com/studies/ai-cost-per-resolution/#finish)

[Cost per accepted result](https://a-samadi.com/tools/ai-agent-cost-calculator/) · [Business AI studies](https://a-samadi.com/studies/business-ai/)
