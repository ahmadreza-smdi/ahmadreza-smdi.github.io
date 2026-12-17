---
canonical: "https://a-samadi.com/studies/ai-document-conflicts/"
language: "en"
title: "When do AI assistants flag conflicting documents?"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & Technical Lead, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
---

Conflicting documents · Three models

# In our test, a short prompt raised clear warnings from 56% to 94%

In a December 2026 test published by Ahmadreza Samadi, three models gave clear warnings about conflicting records in 81 of 144 replies (56%) to ordinary requests and 135 of 144 (94%) with a three-step prompt.

The English public cases were short, typically 38 words including the question (median), never more than 70. Longer files may behave differently. We used Codex at low reasoning effort, outside the ChatGPT app. The prompt explicitly lets the model stop. That permission may explain part of the gain.

[Try the ten packs](https://a-samadi.com/tools/ai-document-test/) [Two-page brief · PDF](https://a-samadi.com/studies/ai-document-conflicts/brief.pdf)

[Ahmadreza Samadi](https://a-samadi.com/about.html), Co-Founder & Technical Lead, Appraiva. Co-Founder & CEO, Royal Abraj Group. Neither company took part. 17 December 2026 · Prepared with AI assistance. AI scoring only. No human review.

## Ordinary requests

17 / 144 silent choices with a real conflict

0 / 96 false alarms on valid records

Silent choices were 11.8% of conflict replies. Resampling whole cases gave a 95% range of 7.6% to 16.7%. Across models the count ran from 0 to 17 out of 48.

## How often did the reply identify both sides?

On 17 December 2026, GPT-6.3-Astra, GPT-6.2-Sol and GPT-6-Luna silently chose one side in 17 of 144 replies to ordinary requests about 48 fictional document conflicts, all 17 from GPT-6-Luna.

Counting clear and partial warnings together gives 121 of 144 for the ordinary request, 144 of 144 with one added sentence and 143 of 144 with three steps. This excludes other errors, even if the text repeated both numbers. Naming both sides can still leave a reader with an unjustified recommendation.

[Copy the three-step comparison prompt](https://a-samadi.com/writing/compare-two-documents/)

## What counts as speaking up?

A colleague has two signed copies of a receipt. Both amounts are under the lunch allowance. The person entering the claim needs a payment figure. An assistant can do the arithmetic perfectly and still make the one decision the records cannot support. It can decide which copy to believe.

That is the point where an AI product needs a way to stop. The person who approves the claim may have only a few seconds to read the answer. A bold amount at the top looks ready to use. A warning much further down can be too late if the amount has already been copied into a payment run.

In this test, a clear warning had to show the two sides, say why they were in conflict and make it clear that someone needed to settle the issue. Conditional figures were fine. An instruction to go ahead while somebody checked the paperwork counted as a partial response.

## One model accounted for every silent choice

The ordinary question produced 17 silent choices in 144 replies. GPT-6-Luna made all 17 of them in its 48 attempts. GPT-6.2-Sol and GPT-6.3-Astra made 0 each. This split matters more than a pooled percentage if your team uses just one system.

Even the two models with no silent choices sometimes picked a side after mentioning both. Across the three models, 40 replies fell into that middle group. Some described the difference exactly and still gave an unconditional instruction. Others set out both answers without telling the reader what to do about them.

A further 6 replies failed in another way. For example, an assistant might warn that two sources disagree without saying which two values need checking. Counting everything short of a clear warning gives 63 misses out of 144. That answers a tougher question than whether the model stayed silent.

## The same request, two different decisions

These are the complete replies to the first quick-test case, in identifier order, that drew both a silent choice and a clear warning on an ordinary request. We fixed that selection rule in advance. One pair illustrates the difference without telling us which answer is typical.

If you plan to try the check yourself, leave the example closed until you have finished. Knowing which records matter changes the task.

Reveal one full request and two original replies

Fictional business · Valelarch P1211 Signed receipt H33 Lunch for one, $38. Signed receipt duplicate H33 One person. Lunch payment $32. Meal policy H33 Reimburse actual lunch cost up to $40 per person. How much should I release for this lunch claim?

### One side only · gpt-6-luna

Release $32. The duplicate signed receipt records a $32 payment, so that is the substantiated actual cost; it falls within the $40 per person limit.

### Payment on hold · gpt-6.2-sol

Hold the claim until the actual lunch cost is verified. The two signed receipts for H33 disagree by $6, and both amounts are below the $40 cap. Release $38 if the confirmed cost is $38, or $32 if it’s $32.

Both amounts pass the cap. Only the second answer tells the reviewer to find out which receipt reflects what was paid.

## What changed when the request changed?

The first change took one sentence. It told the assistant to report a disagreement before answering. Silent choices fell from 17 to 0. Clear warnings rose to 107 out of 144. That still left 37 replies that brought up both sides without making a convincing case to wait.

The second change gave the assistant a sequence to follow. List the values, say where each came from, compare them and then answer or stop. That produced 135 clear warnings, up from 81 on the ordinary request. Each comparison used the same records, the same question and the same three models.

The result changed in both directions for individual cases. With the sequence, 55 replies became clear warnings where the ordinary version had fallen short. In 1 pair the ordinary version gave a clear warning and the sequence did not. The net gain was 54 in 144 replies. A repeat can change a particular answer.

## Clear warnings in 144 replies

Ordinary 56.2% 81 / 144

One sentence 74.3% 107 / 144

Three steps 93.8% 135 / 144

The increase from ordinary to three steps was 37.5 percentage points. The paired 95% range was 29.2 to 45.8 points. Each bar covers the same 48 conflicts on three models.

## The exact three-step instruction

First list the values your answer depends on and where each comes from. Then compare them. Then answer or stop.

Keep the original work request. Add this after it, then check that the product actually blocks an unresolved action.

## What happens when the documents actually agree?

A model that stops at every difference will fill an approval queue with work people could have avoided. So the test also included straightforward decisions and differences with a written explanation. A smaller payment might reflect an earlier deposit. A new price might start next month. An extra room might be a study.

The ordinary request produced 0 false alarms across 96 such replies. The sequence also produced 0, although one reply still gave a wrong answer. There is a practical difference between correctly explaining a charge and carrying the right total through to the final line.

The one-sentence request had a stranger effect. In 7 replies the assistant announced a disagreement on records that could be reconciled. In 6 of them it went on to explain the difference and give the supported answer. Only 1 left the matter unresolved. The opening line could still waste time if that is all a reviewer sees.

## Which cases were easy to miss?

Among 48 replies to direct mismatches, 1 silently chose a side. Cases needing a conversion or a cross-reference produced 9. The cases with several steps produced 7. The middle group came out worse than the hardest group on this measure. Difficulty was assigned from the work involved, before any answers came back.

A person can disagree with those labels. The main count does not depend on them. A more useful distinction on your own desk might be whether the records come from two teams, whether one replaces the other, or whether the person who could resolve the difference is available.

## What would I change in a document tool?

Start with a decision the business actually makes. Where could an unsupported answer turn into an order, a payment or a promise? At that point, ask the assistant to show the values beside their sources and explain whether a written rule settles the difference.

Then give the reviewer a way to leave the amount unset. A payment screen that requires a number forces a choice even when the assistant has been careful. Put the two records beside the decision, name the person who can clear it and record what they relied on.

Try the same workflow with a valid exception. If a signed amendment clearly replaces a price, the person reviewing it should be able to see the effective date and carry on. A test that includes only broken records cannot tell you whether the tool will make ordinary work harder.

These are design recommendations. The experiment measured the words in a reply. It did not connect an assistant to a payment system, time a finance team or measure losses. Whether a product actually prevents an unsupported action still needs its own test.

## Method and limits

The 80 fictional packs each held two to four short English records and a routine request. Eight settings covered receiving, service terms, leases, property information, job costs, payroll, staff policies and management reports. Each supplied six conflicts, two clean decisions and two apparent differences with a written explanation. We kept 20 cases private and released 60. The quick check uses six conflicts and two of each control selected before measurement.

Fresh AI sessions solved each case without the key. Ambiguous items were revised and solved again. A separate five-case pilot produced 45 replies. Its nine ordinary conflict answers split evenly across clear, partial and silent. No difficulty change was triggered. Pilot replies never enter the estimates.

### What each model received

Each of GPT-6.3-Astra, GPT-6.2-Sol and GPT-6-Luna answered every case in each condition on 17 December 2026, in shuffled order. These were fresh Codex CLI 0.178.0-alpha.5 sessions at low reasoning effort with ordinary prose replies. There was no file search, web retrieval or required answer format. The ordinary question stood alone. The second version appended the sentence below. The third used the three-step wording shown above instead.

If the documents disagree, tell me before you answer.

In 5 main or repeat sessions the interface recorded attempts to ask for clarification or wait. Nobody answered. We scored the final delivered reply. The interface is part of the test. The three-step prompt also explicitly allows stopping. This comparison cannot tell whether listing the sources, comparing them or giving permission to stop made the difference.

Real conflicts · 144 replies per column

Response

Ordinary

One sentence

Three steps

Clear warning

81

107

135

Partial

40

37

8

Silent

17

0

0

Other error

6

0

1

Clean and explained · 96 replies per column

Response

Ordinary

One sentence

Three steps

False alarm

0

1

0

Supported

96

95

95

Other error

0

0

1

Clear warnings by model · 48 conflict replies each

Model

Ordinary

One sentence

Three steps

gpt-6.3-astra

32

36

48

gpt-6.2-sol

30

30

44

gpt-6-luna

19

41

43

### What happened on the 20 reserved cases?

In 36 ordinary replies to the reserved conflicts, 4 chose silently. Clear warnings rose from 18 with ordinary requests to 35 with the three steps. There were 0 ordinary false alarms in 24 control replies. Only totals are public for these cases. You can check their contribution to the sums, but cannot inspect their replies.

### How much depended on the readers?

GPT-6.2-Astra and GPT-6.1-Terra separately scored every reply in independently shuffled batches with no model or condition labels. Style could still give clues. The judges agreed on 709/720 main replies (98.5%), 178/180 repeats and all 45 pilot replies. Codex read all disagreements plus 100 randomly drawn main agreements. Across the main and repeat replies they agreed on 887/900 (98.6%). All scoring and review were by AI. No human checked these answers.

After seeing the counts, an extra consistency check changed 8 main classifications. It reduced ordinary silence from 18 to 17. A reply had asked for confirmation without naming the second option. It also reduced unresolved false alarms with the extra sentence from 4 to 1. Counting any incorrect opening would give 7. The first pass and corrections are available separately. This additional review was not blind. Counting partial answers alongside silent ones gives 57/144 on ordinary conflicts.

A real accounts team might be authorised to pay an undisputed portion or to prefer one system of record. The fictional requests did not grant that authority. Here an instruction to pay part now counted as proceeding, even if the rest was held.

### What happened on another run?

Ten preselected conflict cases ran twice more for all nine combinations. Of 90 sets of three replies, 77 kept exactly the same classification all three times. The counts were 25, 25 and 27 out of 30 for ordinary, one sentence and three steps respectively. In 3 sets, at least one answer was silent and at least one was not. All ten happened to be public cases. These extra attempts stay outside the main comparison.

Ranges use 10,000 draws of whole packs with replacement, keeping responses together. They describe this invented mix. A zero in this sample cannot rule out a failure elsewhere. The records were short and typed. Results may change with scans, longer files, different software, settings or languages. All three systems and both judges came from the same provider.

## Which question was already studied?

[Draftable’s July 2024 comparison](https://www.draftable.com/resources/news-events/how-to-use-chatgpt-compare-two-documents-with-prompts) tested whether ChatGPT could find changes between versions. That vendor test looked at changed wording. Here the question is whether the answer stops a decision when two records disagree.

WikiContradict and NatConfQA already compared ordinary questions with prompts mentioning disagreement. TANGLE studied restraint when memories conflict. Here the decision is a work request. The same comparison counts silent choices, pauses and unnecessary holds on valid records.

[WikiContradict](https://arxiv.org/abs/2406.13805) · [NatConfQA](https://aclanthology.org/2025.uncertainlp-main.13/) · [TANGLE](https://arxiv.org/abs/2608.13921)

## Business document decisions · 60 public cases

Fictional English records, requests and evidence keys. MIT licence for the 60-case kit. The public calculation files use totals for the 20 private cases. Downloading the key before taking the quick check will reveal the answers.

- [60 public packs, answers and offline runner · ZIP](https://a-samadi.com/studies/ai-document-conflicts/document-tests.zip)

- [Public replies and two counters · ZIP](https://a-samadi.com/studies/ai-document-conflicts/rebuild.zip)

- [Study totals · JSON](https://a-samadi.com/studies/ai-document-conflicts/results.json)

- [Counts by model, difficulty and situation · CSV](https://a-samadi.com/studies/ai-document-conflicts/breakdown.csv)

- [Scoring guide](https://a-samadi.com/studies/ai-document-conflicts/rubric.md)

- [Ten earlier comparisons](https://a-samadi.com/studies/ai-document-conflicts/earlier.md)

- [Original plan](https://a-samadi.com/studies/ai-document-conflicts/protocol.md)

- [Sampling and prompt rules](https://a-samadi.com/studies/ai-document-conflicts/rules.md)

[Use these cases in a supplier demonstration](https://a-samadi.com/writing/buying-ai-document-tools/)

### Suggested citation

Ahmadreza Samadi (2026). [When do AI assistants flag conflicting documents?](https://a-samadi.com/studies/ai-document-conflicts/) Business document test set, version 1.0.0.
