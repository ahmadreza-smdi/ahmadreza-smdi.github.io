---
canonical: "https://a-samadi.com/now.html"
language: "en"
title: "How I test AI for business decisions | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/now.html#page", "dateModified": "2026-12-30T04:17:43+03:30"}]
---

Ahmadreza Samadi

# How I test AI for business decisions

I build AI products around real business problems. When a supplier shows me a better score, I ask which documents the old system found that the new one missed.

Updated 30 December 2026

I tried two search methods on 60 fictional questions. With two results per question, the number of complete files rose from 22 to 25. Four files became complete. One lost the signed quote for six window decals. The order confirmation still showed the correct $180 total. The quote had slipped to third place. In the main test with three results, all 32 previously complete files stayed complete. [Compare the two rankings](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/retrieval-regression-v1.0.0/regression/README.md) · [Try my AI pilot checklist](https://a-samadi.com/tools/ai-pilot-checklist/) · [Choose a business AI evaluation tool](https://a-samadi.com/tools/)

## AI real estate intelligence

I am based in Dubai and work remotely as Co-Founder & CTO at Appraiva, a US company in Cleveland, Ohio. It builds AI tools that help real estate investors and developers find distressed and off-market properties through imagery analysis and enriched property data.

[My work at Appraiva](https://a-samadi.com/work/appraiva.html)

## Business systems in Dubai

I am Co-Founder & CEO of Royal Abraj Group in Dubai. The group covers property brokerage and documents-clearing services; I lead its digital strategy and technology.

[My work at Royal Abraj Group](https://a-samadi.com/work/royal-abraj.html)

## Did the AI see the instruction?

A print shop has blue paper in stock. The coordinator approved blue for job 14. If an AI assistant sees the stock message but misses the approval, should it get credit for choosing blue?

I’d ask for the message authorizing that choice. Then I’d show the assistant a second version in which the coordinator changed job 14 to red. The last three messages are identical. With just those messages, the assistant has to ask.

In my test of eight fictional jobs, a rule that guessed matched five final decisions. Three of those five matches relied on a clue from a coworker who had no authority to decide. I’d score the decision and its evidence separately. These were scripted replies prepared with AI assistance. No AI model was scored. [Check the eight jobs](https://a-samadi.com/studies/ai-instruction-test/)

What did the demo leave out? [Watch the bakery demo](https://a-samadi.com/watch/business-ai-evaluation-cases.html) to see the detail a fictional assistant missed in a customer’s order. Then ask a different question. Is passing twice enough? [Try the support agent retest calculator](https://a-samadi.com/tools/ai-support-retest/) to see what later runs caught in a separate simulation.

### How many support requests will the AI leave for people?

In a simulation with 3,080 requests, one classifier beat the 90% accuracy target on the cases it handled. It handed off 818 others. A team with room for 817 reviews would fall one short. With one extra slot, the same predictions meet both requirements. [Try both handoff limits](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/tag/support-target-v1.0.0) in the offline calculator. I chose these example limits after the test. For a real trial, set yours first.

What counts as one review? In [one simulated conversation](https://github.com/ahmadreza-smdi/ai-decision-check/blob/approval-workload-v1.0.0/approvals/README.md#follow-one-conversation), a shopping assistant requested an exchange and a return on one order, a cancellation on another and a return on a third. That gives the team one conversation, three orders or four requests to check. I tried all three ways of counting to see [when two hours of review would be enough](https://a-samadi.com/studies/ai-time-savings/#review-time).

Would you open 280 conversations to investigate 280 tool errors? I found those replies in 236 runs of a retail simulation. You can [compare errors per call and per run](https://a-samadi.com/tools/ai-tool-error-rate/), then [count how many reviews overlap with failed tasks](https://a-samadi.com/studies/ai-time-savings/#tool-errors).

### Why check the cases where two AI suppliers agree?

In my fictional trial, both suppliers got 9 of 12 decisions right. Checking all four disagreements would still miss a mistake. Both confirmed a full load after 24 scans. Pallet 23 appeared twice and 24 never appeared. [Try the two-file review](https://a-samadi.com/studies/ai-vendor-scorecard/#try) on the same twelve cases.

Which support tickets should a person check? In a separate test on 3,080 English BANKING77 requests, I filled two queues with 351 tickets each. The first rule flagged tickets when two classifiers disagreed. The other picked the smallest gaps between the first classifier’s top two scores. Only 179 tickets appeared in both queues. [See which mistakes each rule missed](https://a-samadi.com/studies/ai-vendor-scorecard/#model-disagreement). Before switching, I’d ask what happens to the 98 mistakes that would drop out of review.

Before a trial I ask how many cases the team can review. I used one UK retailer’s historical data to predict who would buy again. Across four lists of 100, adding spending history to the model helped it find six more repeat purchases. When I cut each list to 50, it found one fewer than the model without spending history. [See which half of the list made the difference](https://a-samadi.com/studies/ai-repeat-purchase/#next).

A customer asks about a card stuck in a cash machine. Search points to the cash page. If the last version already made that mistake, comparing only with that version can miss it. In a separate fictional test, I kept every question that had worked in either of two earlier versions. [Compare two proposed search fixes](https://a-samadi.com/studies/ai-multilingual-search-evaluation/#repair).

- [AI and business systems](https://a-samadi.com/topics/business-systems-dubai.html)

- [Before You Build the AI](https://a-samadi.com/tools/before-you-build-ai.html)

## Public tools and data

On 18 October I published Evidence Note, a browser-local editor for recording a claim, its source and the next check. It exports HTML, Markdown and JSON, and can reopen a saved JSON note. Source relationships are recorded by the user and are not independently verified by the editor. Its source, download and project page are public on GitHub and Peerlist.

My recent public work includes an AI workflow cost ledger with fictional worked examples, an ACS 2024 rent-burden study covering 386 US metropolitan areas, and a video publication-date checker. Code, data and methods are linked from my media resources.

These releases were prepared with AI assistance. The examples are teaching material and the study is descriptive; they do not report company results, establish investment returns or independently verify the quality of an AI answer.

How often did a booking assistant say yes without saving a booking? In my fictional test, 36 of 106 confirmations were wrong. [Use my business AI data finder](https://a-samadi.com/tools/business-ai-data/) to check the count or find a column in 42 CSV files from 18 studies.

Would a form catch a delivery estimate of 99 days when a supplier promised 12? I checked the outputs of three AI systems on the same 72 DocuBench documents. Of 132 outputs that passed JSON Schema validation, 48 scored below 95% against the reference answers. [See what the schema missed](https://a-samadi.com/studies/ai-document-accuracy/#schema).

[Explore the public resources](https://a-samadi.com/press.html)

## AI in business: selected reading

Four starting points for deciding where AI belongs in a business.

- [Start with the decision](https://a-samadi.com/writing/start-with-the-decision.html)

- [Cost per accepted result](https://a-samadi.com/writing/ai-cost-per-verified-result.html)

- [Test the task, not the demo](https://a-samadi.com/writing/business-ai-evaluation-cases.html)

- [Where AI should stop](https://a-samadi.com/writing/ai-human-review-real-estate.html)

## Can a reviewer find the right property?

I tested a search model with 900 fictional listings. In Persian, I changed how I wrote each property number, for example from 357 to ۳۵۷. The correct listing dropped out of the first ten results in 480 searches and entered in one. [Try the property search test](https://a-samadi.com/studies/ai-property-id-search/)

Finding the record is only the first step. A genuine photo can still be on the wrong listing. [Check which listing gets the photo](https://a-samadi.com/writing/property-data-enrichment.html#photo-retest) in a separate fictional exercise.
