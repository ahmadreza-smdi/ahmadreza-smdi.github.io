# How to compare AI tool error rates

Ahmadreza Samadi · 29 December 2026 · Version 1.0

Open Rates-en.html, Rates-fa.html or Rates-ar.html locally. Choose a change or edit the counts. No uploads. For an accessible text alternative, see rates.csv.

Use one row per tool call and include only runs that called the selected tool. Check that each call has one matched reply. If replies are missing, resolve the gaps before using these figures. Count error replies, then count distinct runs with at least one error. Two errors in one run contribute two to the first count and one to the second. Use all eligible calls and all eligible runs as the respective denominators.

The example uses the June 2025 τ²-bench retail simulations. The [source study](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/tool-errors-v1.0.0) documents provenance and scope. In runs.csv the combination of agent, trial and case identifies a run. Every event ends in an error indicator. See the [event format and upstream credits](https://github.com/ahmadreza-smdi/ai-decision-check/blob/tool-errors-v1.0.0/tool-errors/METHOD.md). The copy of runs.csv retains the study's original bytes. See Sierra-LICENSE.txt for the upstream terms.

Run the following command using Python 3.10 or later in this folder to recalculate rates.csv.

    python3 tool_rates.py

Across the six actions, 280 flagged replies occurred in 236 distinct runs. Seven runs had two kinds of flagged action. The overall row counts each run once. Figures are rounded to the nearest tenth of a percentage point. A positive flag may represent a correct refusal. No real orders, customer harm, vendor ranking or production reliability are measured. Prepared with AI assistance, without independent review.

[Online calculator](https://a-samadi.com/tools/ai-tool-error-rate/)
