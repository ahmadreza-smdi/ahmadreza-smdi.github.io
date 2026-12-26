---
canonical: "https://a-samadi.com/studies/ai-citation-stability/"
language: "en"
title: "Do AI answers cite the same links twice? | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/studies/ai-citation-stability/#page", "dateModified": "2026-12-26T14:48:29+03:30"}]
---

Business AI research · 18 December 2026

# Do AI answers cite the same links twice?

Each of 24 business questions was asked twice. Four pairs of answers cited exactly the same set of links. Thirteen shared some links and seven shared none.

[Inspect a pair](https://a-samadi.com/studies/ai-citation-stability/#example) [Check a claim](https://a-samadi.com/studies/ai-citation-stability/#review) [How it worked](https://a-samadi.com/studies/ai-citation-stability/#method) [Get the data](https://a-samadi.com/studies/ai-citation-stability/#data)

[Ahmadreza Samadi](https://a-samadi.com/about.html) · AI-assisted analysis and writing

48 answers · one search setup

How many pairs matched?

| Overlap | Exact links | Hosts |
| --- | --- | --- |
| Full | 4 | 6 |
| Partial | 13 | 14 |
| None | 7 | 4 |

Counting only website hosts made five of the 24 pairs look more similar. Two became full matches. Three went from no overlap to partial overlap.

## Two answers, the same two hosts

Question Q07 concerned permissions for an AI agent. Each answer cited three distinct links. The codes in the table stand for the recorded addresses. Which link changed?

[Coded observations on GitHub](https://github.com/ahmadreza-smdi/ai-citation-stability/blob/be04e1666420ac9dd64000230e02da5e767d6399/observations.csv)

Links by host for Q07

| Host | Answer A | Answer B |
| --- | --- | --- |
| H01 | E01, E03 | E01, E12 |
| H02 | E02 | E02 |

Show the changed link

The first answer used E03 and the second used E12. Both addresses belong to H01. The answers shared two of four distinct links and both hosts.

E12 appeared in both search logs. Only the second answer cited it. You cannot tell what search returned by reading the citations alone.

## Would you let the agent send the order?

Try a fictional purchasing decision. A supplier’s help page says the assistant can draft a purchase order. A second page explains how a manager approves it. Both AI answers cite that supplier. Does the evidence show that the assistant can send the order on its own?

Show the decision and the missing evidence

Keep the order in draft. Neither passage gives the assistant permission to send it. Look for the rule that names who can send, the spending limit and any required approval. Save the exact passage, its link and the date you checked it.

When two answers agree, pick one claim that would change your decision. Open the cited page in each answer and mark the sentence that supports the claim. If you cannot find it, record the question as unresolved.

[How to set permissions for an AI agent](https://a-samadi.com/writing/ai-agent-permissions-ability-authority.html)

## What the comparison can tell you

On 17 December 2026, one model using experimental live web search in Codex CLI answered 12 English and 12 Persian business questions. Each question ran in two fresh sessions with identical instructions, about seven to eight minutes apart. Search results could change.

Each answer contributes a set of distinct links. Order and repetition do not matter. The first comparison keeps every character in the address. The second keeps only the host, ignores case and removes trailing dots and a leading www.

Across all 24 pairs, 84 links appeared on only one side of a pair. Of those, 14 appeared in both search logs for that question. This happened in 11 pairs. Each address counts once per pair.

A page can move to another address or change at the same address. The study measures link overlap. It cannot tell whether an answer was correct, whether the model read a page or whether a source supported the claim.

This exploratory analysis used previously collected answers. The questions differed by language, and none were in Arabic. The sample is too small and selective to compare languages or generalize to other assistants.

[Read the original study](https://github.com/ahmadreza-smdi/ai-citation-stability/blob/be04e1666420ac9dd64000230e02da5e767d6399/README.md) · [Counting rules in English](https://github.com/ahmadreza-smdi/ai-citation-stability/blob/be04e1666420ac9dd64000230e02da5e767d6399/METHODS.md)

## Did the second team measure it again?

Two reports on different websites give the same figure for a supplier’s median time to first reply. Both say ten minutes. In this fictional case, the buyer needs two independent teams, each using its own set of customer requests. Both teams are independent of the supplier and each other.

Can the buyer quote ten minutes?

Ask which requests each team timed. In S01 both teams used the same requests, so the buyer still needs a second measurement. In S12 the second team used separate requests. That single change meets the buyer’s rule.

We counted citations within each of the 48 saved answers. At least two citations appeared in 44 answers. Counting distinct URLs reduced that number to 42, and counting distinct hosts reduced it to 36. None of these counts establishes independence. [See the counts and the rule](https://github.com/ahmadreza-smdi/ai-citation-stability/tree/source-check-v1.0.0/source-check)

[Try 16 fictional cases offline](https://github.com/ahmadreza-smdi/ai-citation-stability/releases/download/source-check-v1.0.0/Samadi-Source-Check.html). Download the HTML file and open it in a browser. You can also check your own sources without entering their addresses.

## How do you check AI citation accuracy?

A supplier shows you three links. All three lead to the right section. Would you notice if the link to the returns policy had disappeared?

In a separate test on one site, one text reader kept 12 of 156 section destinations when given full web addresses. All 12 were correct. The test covered text extraction before a model answered. [See the 156 destinations and the second reader](https://github.com/ahmadreza-smdi/ai-citation-stability/blob/section-links-v1.0.0/sections/README.md).

Ask for the original list of sections. Count correct links among those returned, then count them again against the full list. Read the cited passages separately to see whether they support the answer.

[Try the offline citation checker](https://a-samadi.com/assets/resources/Samadi-Citation-Check-1.0.zip) · ZIP with a fictional shop and two lists from this site. Extract it and open the HTML file. No installation or upload is needed.

## Compare your own links offline

Unzip the study, open compare.html and choose “Compare your links”. Paste one public address per line from each answer. The tool compares the text locally without opening the links. Leave the search fields blank if you have no logs.

[Study and offline tool · ZIP](https://a-samadi.com/studies/ai-citation-stability/study.zip) [All 24 pairs · CSV](https://a-samadi.com/studies/ai-citation-stability/citations.csv)

[Print the brief in English, Persian or Arabic · PDF](https://a-samadi.com/studies/ai-citation-stability/brief.pdf)

### Citation overlap by exact address and host for 24 pairs of AI answers

In the CSV, filter the last column to 1. Q01 and Q07 match fully by host. Q10, Q12 and Q18 share a host even though they have no exact link in common. The ZIP contains coded observations and the original analysis. The CSV compares the exact and host rows of results.csv for each question.

The codes let you recalculate the counts. The original questions, answers and addresses are withheld, so the codes alone cannot verify the extraction or the content of the sources.

### Cite this comparison

Ahmadreza Samadi (2026). [Do AI answers cite the same links twice?](https://a-samadi.com/studies/ai-citation-stability/)

[Download this reference (RIS)](https://a-samadi.com/studies/ai-citation-stability/samadi-ai-citation-stability-en.ris)

AI assisted with the analysis, checks, writing and translations. No independent human review has been completed.
