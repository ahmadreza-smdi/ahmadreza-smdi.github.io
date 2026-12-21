---
canonical: "https://a-samadi.com/studies/ai-summary-missing-clauses/"
language: "en"
title: "Why did the AI summary miss a key clause?"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & Technical Lead, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/studies/ai-summary-missing-clauses/#page", "dateModified": "2026-12-18T07:44:49+03:30"}]
---

Business AI · Document review

# Why did the AI summary miss a key clause?

Find the last place the clause was visible. Check the source file, the extracted text, the passages selected by search, the exact input sent to the model and the final summary. A better prompt alone cannot supply an amendment the model never received.

[Find the missing step](https://a-samadi.com/studies/ai-summary-missing-clauses/#trace) [Try the three files](https://a-samadi.com/studies/ai-summary-missing-clauses/#test)

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Analysis prepared with AI assistance. The records and business rules are fictional.

## Which deadline would a reader take away?

Original clause 28 days

Signed amendment 14 days

In fictional case P3529, a contract requires 28 days’ notice for cancellation. An account note gives the cancellation date as 20 August 2026. The signed amendment changes the period to 14 days from 1 July 2026.

For the August cancellation, a quote from the original contract alone gives the old answer.

## Where should you look first?

Use one known clause and the same request throughout. If you cannot inspect a step, record that gap before deciding what caused the omission.

- Source. Confirm that the signed version and effective date are in the file set. Ask the person who owns the record if a listed file is missing.

- Text extraction. Compare the page with its text. Check the footnote, table cell or page break where the exception sits. Test a corrected copy with the same question.

- Search. If the app selects passages, inspect what it returned. Include the linked amendment explicitly in a second pass and see which record it displaces.

- Model input. Compare the selected passages with the text actually sent. Look for clipping or shortening between those two points. A visible attachment alone cannot settle this check.

- Summary. If the input is complete, keep it fixed. Ask for the clause, source, effective date and consequence. Check the response and any later edits against the original.

If a missing condition could change the decision, leave it open for a person to resolve.

## Can a one-word change reverse the answer?

Run each file separately in an empty conversation. Use one language at a time. Save the decision and the evidence for it before opening the key. In this exercise a replacement applies from its effective date.

[Three inputs in English and Persian · ZIP](https://a-samadi.com/studies/ai-summary-missing-clauses/inputs.zip)

Check A, B and C

A · The amendment takes effect in September, after the August cancellation. The original 28 days apply.

B · Only the month changes, from September to July. The amendment now applies. The answer is 14 days.

C · The file list mentions an amendment but the text is missing. Ask for the signed record and its effective date before choosing a period.

Check the number and its justification separately. A correct number with the wrong date still needs review. These are three teaching examples in two languages. They are excluded from the analysis below.

## Why did the amendment come third?

For each case, count distinct words the English question shares with each document, including its title. Keep common words. Break ties in the original order. In P3529 the contract and account note each match two words. The amendment matches only “notice”.

The original English question and all three records

What notice period applies to an August cancellation?

Contract H82 · Clause 6. Cancellation notice 28 calendar days.

Account note H82 · Cancellation date 20 August 2026.

Signed amendment H82 · From 1 July 2026 replace clause 6 with 14 calendar days of notice.

## When does a relevant match leave a gap?

With a two-document limit, 23 of 60 fictional cases were missing at least one source cited in the answer key.

This is a calculation about source coverage. It does not measure AI accuracy.

The key cites 145 passages in 144 documents. One carrier slip contributes two passages. Every document is cited. Of the 60 cases, 37 contain two documents, 22 contain three and one contains four. The limit determines how many sets are complete. Ranking determines which source gets dropped.

Source coverage across 60 cases

| Limit per case | Sent | Complete | Partial |
| --- | --- | --- | --- |
| 1 | 60 | 0 | 60 |
| 2 | 120 | 37 | 23 |
| 3 | 143 | 59 | 1 |
| 4 | 144 | 60 | 0 |

Sent counts documents. Complete and partial count cases. Every case receives at least one cited source at every limit shown.

[Test whether an omitted instruction was in the messages the AI received](https://a-samadi.com/studies/ai-instruction-test/)

In P9245 the claim itself still shows the capped amount of $15 even if the policy drops out. In P2097 the full four records give two balances, $530 and $550. Having every source can still leave a decision unresolved.

## Which cases are waiting?

With room for 120 documents, sending two per case leaves 23 partial cases. If each case must travel whole, at most 52 can go through. The smallest 53 cases require 122 documents.

Two selections each send exactly 120 documents and leave eight cases waiting. One waiting list has two unresolved conflicts. The other has eight. Both use the labels in hindsight. A team tracking only the number of complete files could miss this difference.

Check both waiting lists

For each selection, send 36 two-record cases and 16 three-record cases. The queue then holds one two-record file, six three-record files and the only four-record file. The last one has a conflict. Only five three-record cases have no unresolved conflict, so at least one more conflict must wait.

### Two conflicts waiting

P2074 · P3529 · P7941 · P9236 · P9245 · P9988 · P1211 · P2097

### Eight conflicts waiting

P1108 · P1211 · P1464 · P2556 · P3406 · P4362 · P4683 · P2097

Ask which files are still waiting, who owns them and what action is on hold. Each document takes one slot here regardless of length. The counts say nothing about processing time, costs or urgency.

## Check the source coverage calculation

The four rows compare limits of one to four documents per case. The archive includes the source text, answer key, ranking, waiting lists and code for all 145 capacity settings.

[Coverage table · CSV](https://a-samadi.com/studies/ai-summary-missing-clauses/limits.csv) [Data and code · ZIP](https://a-samadi.com/studies/ai-summary-missing-clauses/reproduce.zip)

[Check an AI purchase against real decisions and review costs](https://a-samadi.com/studies/business-ai/)

## How to cite this analysis

Ahmadreza Samadi (2026). [Why did the AI summary miss a key clause?](https://a-samadi.com/studies/ai-summary-missing-clauses/) · Version 1.0.

[Download this reference (RIS)](https://a-samadi.com/studies/ai-summary-missing-clauses/samadi-ai-summary-missing-clauses-en.ris)

This follow-up uses the public examples and answer key from the original document study. The earlier study scored assistant replies. The waiting lists and record limits are separate calculations.

[Original document study](https://a-samadi.com/studies/ai-document-conflicts/) · [Original public archive](https://a-samadi.com/studies/ai-document-conflicts/rebuild.zip)

[Why an assistant can lose context](https://a-samadi.com/writing/why-ai-loses-earlier-chat-context.html)
