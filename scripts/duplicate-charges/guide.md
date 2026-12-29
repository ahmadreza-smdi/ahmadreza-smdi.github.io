# How many duplicated AI charges change a supplier comparison?

Ahmadreza Samadi · 29 December 2026 · MIT

Open Compare.html in a modern browser. The example runs offline and has English, Persian and Arabic controls. For your own totals, choose **Your figures**. Use one currency and the same set of requests. Enter fixed accepted counts. Do not enter task records or personal information. Nothing is submitted. The source link opens the website if selected.

Each plan starts with the reported total before corrections. Remove proven duplicates once. Only include additional charges that might also be duplicates in the unresolved field. If two rows overlap, reconcile them before using this tool. The lowest plausible total removes both groups. The highest removes confirmed duplicates alone. Compare each endpoint divided by that plan's accepted task count. The decision uses exact integer arithmetic. Displayed lower and upper limits round outward at six places.

This calculation assumes the two plans can vary independently and that all other costs are known. Check that tasks and quality requirements match before comparing them. The program does not validate the acceptance rule, detect duplicates from invoices or decide what to pay.

## Reproduce the fictional example

Run `python3 -B compare.py` from the extracted directory with Python 3.10 or later. Compare the output with checks.csv. The three source files in data are from [the OpenTelemetry example](https://github.com/ahmadreza-smdi/ai-workflow-cost/tree/otel-v1.0.0/otel). Both plans delivered three accepted quotes against four requests. Plan B's total is fixed at $1.86. For A, begin with a report that includes all five agent summaries as well as the model calls, for $2.04.

In checks.csv each row names the entries confirmed as duplicates so far. The other entries are still unresolved. In data/scenarios.csv a row instead names the summaries included twice. Each upper bound in checks.csv matches the scenario with precisely the remaining summaries included twice. In the complete fictional records all five are duplicates and A's corrected total is $1.50.

All monetary values in the CSV files are in US dollars. A_low_usd and A_high_usd bound the total for the whole batch. In the cheaper column, A means it must cost less. A or tie means it cannot cost more. Unsettled means either plan could cost less. The 32 rows overlap. They are possible review states of one invented report, with no assigned probabilities. AI-assisted work with no customer data or independent human review.

[English](https://a-samadi.com/tools/ai-duplicate-charges/) · [فارسی](https://a-samadi.com/fa/tools/ai-duplicate-charges/) · [العربية](https://a-samadi.com/ar/tools/ai-duplicate-charges/)
