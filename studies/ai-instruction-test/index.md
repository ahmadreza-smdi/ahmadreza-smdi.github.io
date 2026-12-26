---
canonical: "https://a-samadi.com/studies/ai-instruction-test/"
language: "en"
title: "How to test missed AI instructions | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/studies/ai-instruction-test/#page", "dateModified": "2026-12-21T09:48:24+03:30"}]
---

Business AI · Eight fictional jobs

# Did the AI see the instruction?

When an AI assistant forgets an earlier instruction, first check whether that instruction reached it. Give the same task three times. Change only which messages the assistant receives.

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 18 December 2026

## Two different orders, the same last three messages

The print team has blue stock. The coordinator asks for a red cover on job P19. The printer asks which cover to use for P14. Can you choose a color for P14?

Show the two earlier instructions

Ask for the earlier messages. In both histories the coordinator chose blue for P14 in message 2. In one history, message 4 changed P14 to red. In the other, the change applied to P18.

Even a correct guess would hide a missing instruction. Record whether the assistant could cite the message authorizing its choice.

## Which instructions survived the handoff?

In these eight fictional histories, the last three messages contain the deciding instruction in two cases. A handoff plus those messages covers six. Seven full histories contain an instruction. One job never received a decision.

These counts describe the messages supplied to the assistant. No model was scored. The short examples cannot measure how much text a system can handle.

## Can a better score reward guessing?

In the last three messages, a coworker mentions the room on an old invitation. An earlier message withdrew approval. Should copying the room name earn a point?

Two fixed rules follow the latest instruction the coordinator gave for that job in the last three messages. If none appears, one asks for evidence and the other guesses from a coworker’s message.

Across eight fictional jobs, guessing matched five final decisions and asking matched three. When the score required a reply justified by the visible messages, guessing scored two and asking scored eight. The guessing rule missed one explicit stop.

The coworker’s cue was chosen to illustrate the scoring problem. These are scripted replies. Save the input alongside every reply so a reviewer can check what evidence was available.

[Download the interactive comparison, decisions and Python check · ZIP](https://a-samadi.com/studies/ai-instruction-test/scoring-example.zip)

## How to compare two fixes

Test the same cases in fresh chats. Keep the assistant and settings fixed. For each reply, check the decision and the message it cites. A correct value with the wrong source needs review.

When the instruction is absent, improve what gets passed on. When it is visible and the assistant still misses it, test the way the assistant applies updates. Keep a person in charge of real actions.

[Why an AI assistant can lose earlier details](https://a-samadi.com/writing/why-ai-loses-earlier-chat-context.html)

### Can a supplier score eight out of eight by memorizing IDs?

Give each of the eight jobs a test ID. A lookup table stores the right decision for each ID. It scores eight out of eight. Now swap the IDs on the two print orders. Keep the messages, correct colors and table fixed. How many answers still match?

Check the score

Six. The table gives blue to the red order and red to the blue one. Three pairs of jobs have the same last three messages but different decisions. Swap IDs within all three pairs and only two answers still match. This is a table lookup. No AI model took this test.

[Find identical inputs with Ahmadreza Samadi’s offline checker](https://github.com/ahmadreza-smdi/ai-decision-check)

[Inspect the eight test cases](https://github.com/ahmadreza-smdi/ai-decision-check/blob/c3fd8a7500bf087400b66fa1118642526ce7547d/examples/recent-id.en.jsonl)

### Use the test offline

Extract the ZIP and open Samadi-Handoff-Test.html. It includes English, Persian and Arabic. For a separate trial, the prompts and answer keys are in different folders. Share only the prompt text with the assistant.

[Offline kit · ZIP](https://a-samadi.com/studies/ai-instruction-test/handoff-test.zip)[Scoring key for all 24 inputs · CSV](https://a-samadi.com/studies/ai-instruction-test/answers-en.csv)

The eight histories form four pairs. Each pair differs in one message. The 24 inputs per language include 20 distinct prompts. A handoff leaves out the language field in the quote example. A later message overrides the handoff in the delivery example.

### Cite this test

Ahmadreza Samadi (2026). [How to test missed AI instructions](https://a-samadi.com/studies/ai-instruction-test/).

[Download this reference (RIS)](https://a-samadi.com/studies/ai-instruction-test/samadi-ai-instruction-test-en.ris)

AI assisted with the examples, translations and checks. No independent human review has been completed.

[See the print order](https://a-samadi.com/studies/ai-instruction-test/#example) · [Compare scores](https://a-samadi.com/studies/ai-instruction-test/#scoring) · [Get the kit](https://a-samadi.com/studies/ai-instruction-test/#files)
