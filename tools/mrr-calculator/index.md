---
canonical: "https://a-samadi.com/tools/mrr-calculator/"
language: "en"
title: "MRR and Recall@k calculator | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/tools/mrr-calculator/#page", "datePublished": "2026-12-30T09:05:05+03:30", "dateModified": "2026-12-30T09:05:05+03:30"}]
---

# MRR and Recall@k calculator

Did a search update bury an answer? Compare the rank of one correct article per question. Find out which queries lost that article from the first k results.

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Offline calculator with three search updates and a five-question example. The comparison below works on this page.

[Download the MRR calculator in three languages (ZIP)](https://a-samadi.com/tools/mrr-calculator/Samadi-Search-Ranks-1.0.zip)

## Which update keeps every earlier answer?

Ahmadreza Samadi compared two search edits using the same 144 fictional questions. When the screen shows one result, only edit 65 keeps every earlier hit. When it shows three, only edit 71 does. Both edits score the same on MRR and Recall at each of those limits. [Check the question IDs and article titles](https://github.com/ahmadreza-smdi/multilingual-search-evaluation/blob/3eb3bf33e6e857f6be59b43fe55ab9963c18315d/metrics/results/questions.csv)

## One result

81 of 144 became 82 of 144. MRR rose from 0.5625 to 0.5694.

Show the lost answers at one

Edit 65 lost none. Edit 71 moved the answer to two Arabic questions about hearing other people on a call from first to second. Their IDs are q015 and q093.

## Three results

126 of 144 became 127 of 144. MRR rose from 0.7118 to 0.7176.

Show the lost answer at three

Edit 71 lost none. Edit 65 moved the Persian viewing cancellation guide from third to fourth for q073. In a separate check at two places, neither edit kept every hit.

## Which update would you approve?

Start with the same questions and decide how many results users see. If the first choice is used automatically, check the top result even when a longer list is available. [Compare all 48 combinations of edit and display limit (CSV)](https://a-samadi.com/tools/mrr-calculator/depths.csv)

Both edits 65 and 71 reached 127 of 144 questions at three results and the same MRR of 0.7176. Edit 65 lost the cancellation guide for q073. Edit 71 kept every earlier hit. Check the lost IDs before approving a change. [Try both updates offline](https://github.com/ahmadreza-smdi/multilingual-search-evaluation/releases/download/search-metrics-v1.0.0/Samadi-Search-Scores-en.html)

## Compare two rankings

Extract the ZIP and open Ranks-en.html. Try edits 65 and 71 with the same display limit. Or enter a query ID and its old and new ranks per line, then save the changes as CSV. [Download the MRR calculator in three languages (ZIP)](https://a-samadi.com/tools/mrr-calculator/Samadi-Search-Ranks-1.0.zip)

Use anonymous codes. This page does not send or store your entries. Use one line per question, such as Q1 3 4

Use spaces, tabs or commas. Enter 0 only for a known miss through k. Use complete lists for both searches. The same article must be the target each time.

## Can both scores rise while an answer disappears?

In Ahmadreza Samadi’s fictional help centre test, edit 2442 raised Recall@3 from 126/144 to 129/144. Mean reciprocal rank at three rose from 0.7060 to 0.7269. Five questions gained an answer and two lost it. The Persian card request q108 and the Arabic broken plate request q043 both went from third to fourth. Switch the display limit to four to see them again. At four, both are visible but a new question loses its answer. The Arabic request about a cracked cup, q106, drops from fourth to fifth. [Download the 144 input rows for edit 2442 (CSV)](https://a-samadi.com/tools/mrr-calculator/example.csv)

## How do you calculate MRR and Recall?

MRR is mean reciprocal rank. At three, award 1 for first place, ½ for second, ⅓ for third and 0 for anything lower. Divide the sum by the number of questions, including misses.

With one correct article per question, Recall@k is the share that find it in the first k results. For ranks 1, 2 and 4 at k = 3, MRR is 0.5000 and Recall is 0.6667.

If more than one article is relevant, use the full list of judgments. The Python checker can distinguish a partial loss from losing every answer. [Compare multiple correct articles in Python](https://github.com/ahmadreza-smdi/multilingual-search-evaluation/blob/3eb3bf33e6e857f6be59b43fe55ab9963c18315d/metrics/METHOD.md)

One text model ranked articles for fictional questions in English, Persian and Arabic. I chose these examples after seeing the results. AI helped with the code, analysis and translations. No independent review. [Ahmadreza Samadi · 2026](https://github.com/ahmadreza-smdi/multilingual-search-evaluation/blob/3eb3bf33e6e857f6be59b43fe55ab9963c18315d/metrics/README.md)

[What if reviewers disagree about the right answer?](https://a-samadi.com/studies/ai-multilingual-search-evaluation/#results) · [All business AI evaluation tools](https://a-samadi.com/tools/)
