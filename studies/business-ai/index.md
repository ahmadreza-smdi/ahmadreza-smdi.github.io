---
canonical: "https://a-samadi.com/studies/business-ai/"
language: "en"
title: "Business AI research and tools | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/studies/business-ai/#page", "dateModified": "2026-12-26T15:19:55+03:30"}]
---

A buyer’s guide · December 2026

# Business AI research and tools

Would you switch if an AI supplier halved the price per attempt? I’d ask how many results we can use and how long it takes to check them.

[Costs](https://a-samadi.com/studies/business-ai/#cost) [Documents](https://a-samadi.com/studies/business-ai/#documents) [Supplier test](https://a-samadi.com/studies/business-ai/#evaluate) [EU data](https://a-samadi.com/studies/business-ai/#adoption) [Sources](https://a-samadi.com/studies/business-ai/#cite)

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 18 December 2026 · Prepared with AI assistance

A fictional batch of 100 attempts

Where did the $10 saving go?

| Cost | Today | New offer |
| --- | --- | --- |
| AI attempts | $20 | $10 |
| Human review | $30 | $40 |
| Total | $50 | $50 |

In this fictional comparison, halving the price saves $10 on 100 attempts. With 80 accepted results either way, 20 extra minutes of review at $30 an hour use up the saving.

## How much extra review can you afford?

The current price is 20 cents per attempt. The new price is 10 cents. One hour of review at $30 brings the current bill to $50. Dividing by 80 accepted results gives $0.625 each.

Now suppose the new option needs 90 minutes of review. How many accepted results would match the current cost per result?

Check the answer

You need 88. The attempts cost $10 and the review costs $45. Dividing $55 by $0.625 gives 88. At 80 results you would pay $0.6875 each, a 10% increase.

Review time at equal cost per result

| Accepted results | Minutes | Extra minutes |
| --- | --- | --- |
| 72 | 70 | 10 |
| 80 | 80 | 20 |
| 88 | 90 | 30 |

Holding the quality rule fixed, every four fewer accepted results cut the available review time by five minutes in this example.

### How to calculate the limit

Multiply the new accepted count by $0.625. Subtract the $10 for attempts. Each dollar left pays for two minutes of review. With fewer than 16 accepted results, even zero review time cannot match the original cost per result.

A required check stays in place even if it makes the offer too expensive. Count retries as attempts and each accepted task once. Compare similar work. Price any unfinished tasks, delays and mistakes separately.

[Try your numbers in the cost calculator](https://a-samadi.com/tools/ai-agent-cost-calculator/) [All 100 scenarios · CSV](https://a-samadi.com/studies/business-ai/review-limits.csv)

## Would the assistant stop a payment?

A service agreement credits $80 for every complete hour of downtime after one 30-minute allowance. The summary claims three hours. The outage log lists 70, 50 and 89 minutes. Would you accept a $240 credit?

See what changes with one more minute

Hold the decision. The log gives 179 minutes after the allowance, or two complete hours worth $160. Ask the supplier to reconcile the difference. With 90 minutes in the last entry, the total reaches 180 and both records support $240.

[Print Ahmadreza Samadi’s exercise and answer key, pages 1 and 2 · PDF](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/main/changes/Samadi-One-Minute.pdf)

### Did the answer flag the conflict?

In a different test of 48 short fictional conflicts in English, three models gave clear warnings in 81 of 144 replies to ordinary requests and 135 of 144 with a three-step prompt. The prompt also gave permission to stop. AI scored the replies without human review.

Judge the proposed action. A reply can quote both amounts correctly and still tell a colleague to pay one of them. The warning counts alone cannot predict performance on your documents.

[See the warning counts](https://a-samadi.com/studies/ai-document-conflicts/) · [Try ten cases](https://a-samadi.com/tools/ai-document-test/)

### Should we publish an 80% delivery rate?

In Ahmadreza Samadi’s fictional dashboard test, all three AI assistants picked 80% on the first ordinary request. The dispatch table showed 200 completed deliveries out of 250. The monthly report said 85%. Two replies mentioned the conflict and still picked 80%. [Try three requests and decide when to publish](https://github.com/ahmadreza-smdi/ai-document-conflicts/tree/main/dashboard).

### Did the correction reach the assistant?

In a separate test, a simple word search returned identical text before and after 11 of 36 corrections that changed the required decision. It took the top two files in the published order. The corrections came from 18 fictional cases. This test measured file selection without running an AI model.

Change one number, keep the question fixed and compare the exact passages delivered. If the log is missing both times, inspect file selection first.

[Trace a missing clause](https://a-samadi.com/studies/ai-summary-missing-clauses/) · [Check all 54 comparisons](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/main/changes/README.md)

### Can 540 rows hide a missing AI test?

Three systems each answer the same 60 cases under three different instructions. You expect 540 replies. The file has 540 rows, but one batch of 60 appears twice in place of another. How many planned replies do you have?

Check the count

480. Match each row to the system, instruction, run and case ID in your original plan. Then check the request logs. A copied batch with new labels can pass the first check.

[Try Ahmadreza Samadi’s offline trial checker](https://github.com/ahmadreza-smdi/ai-document-conflicts/tree/main/trial)

## What does a higher score hide?

A printer asks which cover to use for job P14. The last three messages mention blue stock and a red cover for P19. A supplier’s assistant picks blue. The full order says blue. Would you give it a point?

Score the answer twice

Give it a point for matching the order and zero for evidence. Change one earlier message so P14 now needs red. The assistant sees the same three messages. It should ask for the instruction in both versions.

I compared two rules on eight fictional jobs. Both follow any applicable instruction in the last three messages. When it is missing, one asks for it and the other guesses from a coworker’s remark.

Guessing matched five final decisions and asking matched three. Only two replies under the guessing rule were justified by the messages shown. Asking earned all eight points on that measure. One guess missed an instruction to stop. These were scripted replies. No AI model was tested in this example.

Before the demonstration, write down which message authorizes each action and when to pause. Ask both suppliers to keep the exact input and the reply. Check missed stops separately before you compare the price per accepted result.

[Try the eight jobs and compare the scoring rules](https://a-samadi.com/studies/ai-instruction-test/#scoring)

Give a supplier the last three messages from each of eight fictional jobs. Can a fixed rule get 90% right? [Try the offline checker](https://github.com/ahmadreza-smdi/ai-decision-check). The same messages call for different decisions. At most five of the eight decisions can match. No model was scored.

### Can an AI support agent pass twice and still fail?

In one split of the June 2025 τ²-bench telecom simulation, GPT-4.1 passed 42 of 114 tasks on the first try. It passed 30 of those again. On two further checks, 8 of the 30 failed at least once. Ask the supplier to reserve two runs for checking and show which tasks failed after two passes. [Check all 12 splits and the cost of retesting](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/58ae1b281f07b2e48f15d2d6e77ed8816cf37496/examples/retest/README.md)

[Try the support agent retest calculator with your own results](https://a-samadi.com/tools/ai-support-retest/)

### Which questions did the search update get wrong?

In my fictional help centre, a customer typed “The machine swallowed my card”. After an edit, the first result changed from a card article to a cash article. English search got 29 of 48 questions right, up from 28. Two fixes hid one new mistake. Ask the supplier for every question that used to find the right page and now misses it. [Check the search results in three languages](https://github.com/ahmadreza-smdi/multilingual-search-evaluation/blob/v1.0.0/README.md) · [Cite the study (v1.0.0)](https://github.com/ahmadreza-smdi/multilingual-search-evaluation/blob/v1.0.0/CITATION.cff)

### Could four correct answers be a lucky guess?

Fictional exercise by Ahmadreza Samadi · [My work matching photos to property records](https://a-samadi.com/work/appraiva.html)

A property portal attaches a photo only when the listing number matches the verified source. For four fictional cases involving properties 357 and 852, suppose a supplier says review, attach, attach, review. All four are right. I keep the listings in place and swap the two source numbers in every row. How many answers stay right?

Check the second score

None. For listing 357, a photo from 852 needs review. Swap its source to 357 and it belongs on the listing. Each of the four decisions flips. A supplier who repeats the same answers goes from four correct to zero.

[Repeat the test with the property scorecard](https://github.com/ahmadreza-smdi/ai-decision-check/blob/main/property/README.md). Use codes 357-852-07 and 357-852-00. Keep the codes private and give the supplier one case at a time.

### What if the listing never reaches the reviewer?

For an Arabic search I changed only the digits in the request, from 357 to ٣٥٧. The correct property fell from first to 762nd. That drop was unusual. Across 900 fictional listings, 399 correct matches left the first ten results and none entered. The model read text only. [Compare the two searches](https://a-samadi.com/studies/ai-property-id-search/)

### Did both answers cite the same page?

A link to a supplier’s help centre and a link to its refund terms can share a website. Which page actually states the deadline? Ask twice, then save the exact address and the passage supporting each answer.

In one search setup, I asked 12 English and 12 Persian business questions twice each. Four pairs cited identical sets of links, 13 shared some links and seven shared none. Comparing only the website hosts made five pairs look more similar. Shared links alone cannot establish that an answer is correct.

[Check the 24 pairs and the comparison method](https://a-samadi.com/studies/ai-citation-stability/)

[Can a booking assistant confirm two visitors for one slot? Try the four booking rules.](https://a-samadi.com/studies/ai-booking-confirmations/)

## What can an adoption figure tell a buyer?

In Eurostat’s surveys of selected industries, reported use of AI among EU firms with at least ten people rose from 19.9% in 2025 to 32.5% in 2026. That tells you how common use was. It cannot tell you whether a purchase paid off.

Look at company size too. In 19 of 26 EU countries with four unflagged estimates, the gap between large and small firms widened in percentage points. In all 26, use grew faster relative to its starting share among small firms.

[Compare firms by sector and size](https://a-samadi.com/studies/business-ai-adoption/) · [Check country figures and exclusions](https://a-samadi.com/studies/ai-adoption-gap/)

Which businesses actually use AI for a specific task? Compare the share of all firms with the share of AI users in three EU sectors. Each example includes a supplier test.

[Real estate](https://a-samadi.com/studies/ai-real-estate-eu/) · [Construction](https://a-samadi.com/studies/ai-construction-eu/) · [Transport and storage](https://a-samadi.com/studies/ai-transport-storage-eu/)

## How to cite and reproduce the work

Cite this guide for the cost example and the individual studies for their results. The ZIP includes the Python calculation, 100 scenarios and 34 references. English and Persian each cover the guide, the calculator and eleven studies. The Arabic file covers this guide and seven studies.

Ahmadreza Samadi (2026). [Business AI research and tools](https://a-samadi.com/studies/business-ai/).

### How do I cite a finding?

Ahmadreza Samadi asked 24 business questions twice in one search setup. For four of the 24 questions, both answers cited exactly the same set of links. The comparison did not assess accuracy.

Ahmadreza Samadi (2026). [Do AI answers cite the same links twice?](https://a-samadi.com/studies/ai-citation-stability/)

Import one format per language. The ZIP also includes CSL JSON and a note on what each source covers.

[13 English references · RIS](https://a-samadi.com/studies/business-ai/sources-en.ris) [Download the calculation and RIS references · ZIP](https://a-samadi.com/studies/business-ai/research.zip)

### Which file did I save?

Eleven versions of Ahmadreza Samadi’s reference archive share the name research.zip. [Download the offline file reader (ZIP)](https://a-samadi.com/studies/business-ai/Samadi-File-References.zip). Extract the reader, open Identify.html and select the original file you saved. The reader checks 135 file versions on your device and lets you save a citation for an exact match. A match cannot confirm a study’s conclusions.

### Follow the research

Copy the link to the [English Atom feed](https://a-samadi.com/studies/business-ai/feed.xml) into your feed reader to follow new studies and revisions.

These examples use invented business records and prices. No employer or customer results were used. AI assisted with the guide, translation and checking. There was no independent human review.
