---
canonical: "https://a-samadi.com/studies/ai-multilingual-search-evaluation/"
language: "en"
title: "Multilingual search evaluation | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/studies/ai-multilingual-search-evaluation/#page", "datePublished": "2026-12-28T23:23:05+03:30", "dateModified": "2026-12-30T09:05:05+03:30"}]
---

Multilingual search evaluation · Fictional help centre

# Search improved. Which question lost its answer?

When I changed one example in a help centre, the first three results answered 126 questions instead of 123. Four questions gained a useful article. One lost it.

[Find the loss](https://a-samadi.com/studies/ai-multilingual-search-evaluation/#question) [See all 64 cases](https://a-samadi.com/studies/ai-multilingual-search-evaluation/#results) [Choose a review order](https://a-samadi.com/studies/ai-multilingual-search-evaluation/#review-order) [Try the checker](https://a-samadi.com/studies/ai-multilingual-search-evaluation/#checker) [Check a tie](https://a-samadi.com/studies/ai-multilingual-search-evaluation/#export) [Check a fix](https://a-samadi.com/studies/ai-multilingual-search-evaluation/#repair) [Cite this result](https://a-samadi.com/studies/ai-multilingual-search-evaluation/#cite)

[Ahmadreza Samadi](https://a-samadi.com/about.html) · AI-assisted analysis and writing

Each trial starts at 123 of 144. Only the first uses the original key.

| Final count | Gained | Lost |
| --- | --- | --- |
| 126 · Original | 4 | 1 |
| 127 · Example A | 5 | 1 |
| 127 · Example B | 4 | 0 |

Both examples end at 127. Which one would you accept if every old success had to survive?

## A cracked cup and a cash machine

A customer wrote in Persian, “My order arrived, but the cup was cracked.” The damaged-item article kept the same search score. After I added a cash withdrawal example to another article in three languages, that article moved ahead of it.

Look at the ranks for question q095. Would a customer who sees three results still find the damaged-item article?

Check the answer

No. It fell to fourth place. With four results the same article is visible both times. Ask the supplier to test the number of results a customer actually sees.

Position for the Persian question q095

| Article | Before | After |
| --- | --- | --- |
| Damaged item | 3 | 4 |
| Cash retained | 16 | 3 |

A smaller number means a higher position. The study key accepts the damaged-item article for this question.

## What if reviewers accept a different answer?

Ahmadreza Samadi compared 144 fictional questions at three results per question. With the answer key and simulated ratings for the old results, 18 pairs still need a label. Only six can affect the count. Trying yes and no for each gives 64 combinations. [All 64 combinations · CSV](https://a-samadi.com/studies/ai-multilingual-search-evaluation/same-total.csv)

Hypothetical combinations by final count · Ahmadreza Samadi

| Answered | No losses | One loss |
| --- | --- | --- |
| 126 | 0 | 1 |
| 127 | 1 | 5 |
| 128 | 5 | 10 |
| 129 | 10 | 10 |
| 130 | 10 | 5 |
| 131 | 5 | 1 |
| 132 | 1 | 0 |

Each row counts combinations. At 127 successes, five combinations lose the answer to q095 and one keeps it. In example A the reviewer accepts an alternative for q143. In B the reviewer accepts one for q095 instead. The original key rejects both alternatives.

All 64 combinations improve the total. In 32, a previous success disappears. Counting possible choices cannot tell us how likely a reviewer is to make them.

### Which result needs a human decision first?

Ask whether the cash article is useful for the cracked cup. It is the only open decision that can reveal a loss. If your rule requires an improvement without losing a single answer, this one check settles it here. Check the other five to report exact totals.

One useful result can leave a file incomplete. [Compare three results with five on a separate set of business questions.](https://a-samadi.com/tools/rag-hit-rate/#compare)

A second experiment kept the answer key fixed. Two changes reached 127 of 144 questions with identical mean reciprocal rank. Only one lost a previous hit. [Compare MRR and Recall for both changes](https://a-samadi.com/tools/mrr-calculator/)

## Which search result should you check first?

For this five-point rule, check the answer you might lose first. In Ahmadreza Samadi’s fictional search test, checking q095 first took 176 checks across 64 possible answer keys. Checking it last took 240. Each new answer earned one point and losing an old one cost five.

Would you change the search if it fixed four questions but broke one? Under this rule the change scores minus one. Switch only for a positive total. Stop when no remaining judgment could change your decision.

Four gains are certain. If the new article helps the customer with the cracked cup, nothing can be lost. One check settles it. Otherwise two more gains are enough to switch. Four rejections among the five remaining alternatives are enough to keep the old search.

One fixed order per row, tested on all 64 keys

| Place of q095 | Total checks | Decided within two checks |
| --- | --- | --- |
| 1 | 176 | 32 |
| 2 | 208 | 32 |
| 3 | 224 | 16 |
| 4 | 232 | 16 |
| 5 | 236 | 16 |
| 6 | 240 | 16 |

The first position took fewer checks in 34 cases, the same in four and more in 26. The five other questions stayed in ID order. Both orders could still take six checks. These are counts of scenarios. No time savings or probabilities were measured.

I tried all 720 orders of six checks. Each position represents 120 orders with the same total. I chose the example weights after seeing the search results. Change the penalty to four points and both orders take 126 checks. Keep mandatory reviews separate.

[Compare ten penalty weights (CSV)](https://a-samadi.com/studies/ai-multilingual-search-evaluation/review-order.csv) · [Six judgment pairs](https://github.com/ahmadreza-smdi/multilingual-search-evaluation/blob/review-judgments-v1.0.0/judgments/results/review-first.csv)

[Try the review offline with data and code (ZIP)](https://a-samadi.com/studies/ai-multilingual-search-evaluation/Samadi-Review-Order-1.0.zip)

Unzip and open Review.html. Try case-03 with five points. Moving q095 to the end saves one check in that case.

## Compare your own search results

Download the file and open it in a browser. Replay the example or use anonymous question and article IDs. Keep the same questions and display limit for both runs. The tool works offline in English, Persian and Arabic.

[Offline checker · HTML](https://github.com/ahmadreza-smdi/multilingual-search-evaluation/releases/download/review-judgments-v1.0.0/Samadi-Search-Judgments.html) [Data, code and tests · ZIP](https://a-samadi.com/studies/ai-multilingual-search-evaluation/Samadi-Search-Judgments-1.0.zip)

[Instructions and worked cases](https://github.com/ahmadreza-smdi/multilingual-search-evaluation/blob/review-judgments-v1.0.0/judgments/README.md) · [Study ZIP on GitHub](https://github.com/ahmadreza-smdi/multilingual-search-evaluation/releases/download/review-judgments-v1.0.0/Samadi-Search-Judgments-1.0.zip)

## How many search results should a supplier export?

Keep the order people saw. For a screen showing three results, ask for row four. If its score matches row three, keep going until the first lower score or the confirmed end of the list. This works when scores descend and no rows are missing.

Take the Persian question about a card stuck in an ATM. After edit 1600, the third and fourth scores both read 0.25. Row five reads 0.24. At full precision the card article came fourth. Sorting the rounded scores by lower article ID first would put it back on screen.

Lists still tied at the last exported row · two decimal places

| Rows sent | Lists still tied |
| --- | --- |
| 4 | 27219 |
| 5 | 4231 |
| 6 | 400 |
| 7 | 14 |
| 8 | 0 |

In Ahmadreza Samadi’s follow-up, 27,219 of 275,040 lists had a tie across the third and fourth results. The intended article was in that tie on 669 lists covering just five questions. A tie alone cannot establish that an answer was lost.

I paired 144 fictional questions with 1,910 distinct versions of the search index from one model. I rounded the scores to two decimal places. Eight rows were enough here. Other lists may need more.

[Check your score export offline (ZIP)](https://a-samadi.com/studies/ai-multilingual-search-evaluation/Samadi-Export-Depth-1.0.zip) · [Counts by export size (CSV)](https://a-samadi.com/studies/ai-multilingual-search-evaluation/export-depth.csv)

Extract the ZIP and open Check.html. Paste one score per line for one query. Ask for the original scores and the rule for breaking ties before you re-sort. [Inspect the ATM example and original rankings on GitHub](https://github.com/ahmadreza-smdi/multilingual-search-evaluation/blob/ranking-ties-v1.0.0/ranking-ties/README.md)

## How many answers can a better search score hide?

A question passes if one of the first three articles answers it. With 123 passes before the edit and 126 after, how many questions could have lost their answer?

The same 144 questions under one answer key

| Case | Lost | Gained | Changed |
| --- | --- | --- | --- |
| Fewest losses | 0 | 3 | 3 |
| Worked example | 1 | 4 | 5 |
| Most losses | 18 | 21 | 39 |

After the edit, 18 questions fail. All 18 could have passed before. In that case all 21 earlier failures would have to become passes. The outer rows use only the two scores. They ignore the rankings.

In the actual run with the original key, five questions changed status. Subtract the net gain of three from five and divide by two. That leaves one loss, q095. Only a switch between pass and fail counts as a change here.

[Check the first row (CSV)](https://a-samadi.com/studies/ai-multilingual-search-evaluation/same-total.csv) · [Try your own scores offline (ZIP)](https://a-samadi.com/assets/resources/Samadi-Score-Changes-1.0.zip)

## Can a search fix pass while the old error remains?

Yes. Compare a proposed fix with both earlier versions. A question the last edit already got wrong can disappear from a test that checks only recent successes.

A cash machine kept a customer’s card. The original search found the card page. After I added a phrase about cash, it showed the cash page instead. The same thing happened in Persian.

Which addition keeps all 85 earlier successes?

| Added phrase | Correct out of 144 | Old losses still open |
| --- | --- | --- |
| Taxi destination | 83 | 2 |
| Bank card | 86 | 0 |

The original got 79 right. The cash edit fixed six and lost two. Both additions kept all 83 recent successes. Only the card example restored both lost answers and got one more right.

In Ahmadreza Samadi’s 133 follow-up trials, 44 changes kept every correct answer from the last version. Only four of those 44 kept every answer that had worked in either earlier version.

This separate test checks only the first result. I tried seven additions after each of 19 edits with one model. Just four distinct questions account for all the original losses. The fictional cases cannot predict a supplier’s error rate.

[Compare three versions offline (HTML)](https://github.com/ahmadreza-smdi/multilingual-search-evaluation/releases/download/search-repair-v1.0.0/Samadi-Search-Repair.html) · [All 133 trials (CSV)](https://a-samadi.com/studies/ai-multilingual-search-evaluation/repair-checks.csv)

Save the file and open it in your browser. Select Bank card to see which questions returned. For your own test, use anonymous IDs and the same answer key in all three runs. [Original cases and Python checker](https://github.com/ahmadreza-smdi/multilingual-search-evaluation/blob/search-repair-v1.0.0/REPAIR.md)

## How I counted the answers

A question counts once if at least one displayed article helps. I compared the same questions before and after the edit. The remaining twelve unjudged pairs cannot change the count because those screens already contain a useful article.

I chose edit 281 after examining one model’s rankings. I tested the alternatives after seeing the original results. No human review time or customer satisfaction was measured. [Source rankings](https://github.com/ahmadreza-smdi/multilingual-search-evaluation/blob/display-depth-v1.0.0/depth/results/screen/cases.csv) · [Repeat the calculation](https://github.com/ahmadreza-smdi/multilingual-search-evaluation/blob/review-judgments-v1.0.0/judgments/same_total.py)

This example uses one model and fictional questions. It cannot establish that one language performs better than another.

### Cite this result

In Ahmadreza Samadi’s 2026 test of 144 fictional support questions, four gained an answer and one lost it under the original key when only three results were shown. [Multilingual search evaluation](https://a-samadi.com/studies/ai-multilingual-search-evaluation/#results) · [RIS](https://a-samadi.com/studies/ai-multilingual-search-evaluation/samadi-ai-multilingual-search-evaluation-en.ris)

AI assisted with the code, analysis, writing and translation. No independent reviewer has checked this study.

## Related decisions

[Which property IDs went missing?](https://a-samadi.com/studies/ai-property-id-search/#comparison) · [How should buyers compare two suppliers who tie?](https://a-samadi.com/studies/ai-vendor-scorecard/) · [Business AI research and tools](https://a-samadi.com/studies/business-ai/)
