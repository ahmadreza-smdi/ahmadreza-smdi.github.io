---
canonical: "https://a-samadi.com/tools/compare-ai-models/"
language: "en"
title: "Compare two AI models for support tickets | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/tools/compare-ai-models/#page", "datePublished": "2026-12-30T05:26:16+03:30", "dateModified": "2026-12-30T19:24:45+03:30"}]
---

# Compare two AI models for support tickets

Test both models on the same requests. For each type, multiply the share each model gets right by the number of requests you expect. Add the two results for each model.

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Support ticket classification

[Try three cases](https://a-samadi.com/tools/compare-ai-models/#cases) · [Check the calculation](https://a-samadi.com/tools/compare-ai-models/#example) · [See the study](https://a-samadi.com/tools/compare-ai-models/#research) · [Compare error costs](https://a-samadi.com/tools/compare-ai-models/#error-cost) · [Ask for proof before upgrading](https://a-samadi.com/tools/compare-ai-models/#supplier)

## Which model would you pick for 1,200 requests?

Open a case to reveal the score. Only the mix of delivery and return requests changes. The counts below are estimates for a fictional shop.

600 deliveries and 600 returns

A would get 990 right. B would get 1,050 right.

800 deliveries and 400 returns

A would get 1,040 right. B would get 1,040 right.

1,000 deliveries and 200 returns

A would get 1,090 right. B would get 1,030 right.

[Download all 13 cases](https://a-samadi.com/tools/compare-ai-models/shop.csv)

## Use your numbers

For other volumes, save the calculator and open it locally. Enter both models’ correct counts on the same samples and the expected volume of each topic. It needs no ticket text. [Download the offline calculator](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/routing-mix-v1.0.0/Samadi-Compare-Two-Models.html)

[Two-row example](https://a-samadi.com/tools/compare-ai-models/example.csv)

## Why can a model with fewer correct answers win?

The shop tests each model on 100 delivery questions and 100 returns. Model A gets 95 deliveries and 70 returns right. Model B gets 85 deliveries and 90 returns right. B leads by 10 correct answers on the test.

The shop expects 800 delivery questions and 200 returns. Model A would get about 900 right and B about 860. The advantage on deliveries now matters more.

At 400 deliveries and 200 returns, each model scores 520 out of 600. Two delivery questions offset one return. Above that ratio, A leads. Below it, B leads.

Model B wins on a balanced test. Model A wins when four out of five questions concern delivery. Neither model changed.

## How much can a change in the ticket mix matter?

I tested two simple classifiers on 3,080 English requests in BANKING77. One used words. The other added adjacent word pairs. They matched 2,461 and 2,446 reference labels respectively, with 40 examples per category.

I chose four categories after seeing the results. Moving 32 units of weight from each of two categories to each of two others put the second model ahead. I then counted every choice that moved the same amounts. Only 7 of 8,119,650 put it ahead. All 7 increased the weight of both identity verification topics.

[Study and seven cases](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/routing-mix-v1.0.0/examples/mix/README.md) · [Counts for all 77 topics](https://a-samadi.com/tools/compare-ai-models/weights.csv) · [All margins](https://a-samadi.com/tools/compare-ai-models/directions.csv)

These are counts of a specific change, not the odds of a model winning at work. The original messages are in English. Some are repeated. The study measures agreement with labels, and these two classifiers do not generate answers.

I grouped and reweighted the published BANKING77 labels from Casanueva and colleagues (2020). The shop example is fictional. I used AI assistance to prepare the analysis. It has no independent review. [Original data paper](https://aclanthology.org/2020.nlp4convai-1.5/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

## When can a more accurate AI model cost more to correct?

It depends on who fixes a misrouted ticket. In Ahmadreza Samadi’s test on 3,080 English BANKING77 requests, A made 619 errors and B made 634. A made 15 fewer mistakes. In a hypothetical pricing example, B was cheaper when an automatic top-up specialist had to handle tickets sent there by mistake.

Suppose a mistake costs one unit, or five if it sends an automatic top-up request to the wrong team. Both models missed 6 such requests. A costs 643 units and B costs 658.

Now charge five units only for unrelated requests sent to the top-up team. A sent 8 there and B sent 4. Add four extra units per case. A costs 651 and B costs 650. At 4.75 times the normal price they tie at 649 units.

At five times the normal price, switching the rule changed the cheaper model for 10 of 77 topics tested one at a time. These prices are hypothetical. Before choosing a model, time both teams on the same mistakes.

[Study and method](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/misroutes-v1.0.0/examples/misroutes/README.md) · [All comparisons (CSV)](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/misroutes-v1.0.0/Samadi-Routing-Errors.csv) · [Download the offline error cost calculator](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/misroutes-v1.0.0/Samadi-Routing-Errors.html)

## What should I ask an AI vendor before I switch?

Ask for the old and new predictions on the same case IDs. Choose a case that must pass before you see the scores. If its result is missing, leave the decision open.

A request you can copy

Please return one row per case with its ID, expected team, current team and proposed team. Include failed and unanswered cases. Flag any previously correct case that now goes to the wrong team. Show the result for the stop-shipment request separately.

[Supplier questions, five tickets and printable worksheet (ZIP)](https://a-samadi.com/tools/compare-ai-models/Samadi-AI-Vendor-Questions-1.0.zip)

A fictional shop needs at least three of five tickets routed correctly. The order desk must receive X1, a request to stop shipment. Both candidates get three right, fix two mistakes and lose one correct answer. Which one meets both rules?

Option 1 sends X1 to delivery and keeps the delivery date question X5 with delivery. Option 2 sends both to the order desk.

Check the two tickets

Only option 2 passes. It misses X5, but X1 reaches the people who can still stop the order. The totals alone cannot tell you which ticket was lost.

In Ahmadreza Samadi’s fictional shop test, 12 of 243 possible routing lists matched the same report. Only 6 sent X1 to the order desk. [All routing lists (CSV)](https://a-samadi.com/tools/compare-ai-models/supplier-cases.csv)

The report says three correct, four changes and one change between two wrong teams. The original model got two right. Each ticket has one correct team and three possible destinations. These counts describe possible lists, not the odds of a failure.

I checked the same question on two simple classifiers using 3080 English BANKING77 requests. Switching from B to A added 15 correct routes overall, with 125 fixes and 110 previously correct routes lost. The counts cannot tell you how serious each mistake was. [Check the matched results](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/negative-flips-v1.0.0/examples/negative-flips/README.md) · [Calculate lost answers offline](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/negative-flips-v1.0.0/Samadi-Negative-Flips.html)

## What to check before switching

A rare mistake can cost more than many routine corrections. Check serious errors separately. Repeat the test on fresh requests if the difference is small or the mix changes. This calculation assumes each topic keeps its measured accuracy.

[All business AI tools](https://a-samadi.com/tools/) · [Estimate human review time](https://a-samadi.com/tools/ai-review-capacity/)
