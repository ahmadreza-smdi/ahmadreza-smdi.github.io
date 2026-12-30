---
canonical: "https://a-samadi.com/tools/ai-chat-handoff/"
language: "en"
title: "How to continue an AI chat in a new chat | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/tools/ai-chat-handoff/#tool", "dateModified": "2026-12-30T18:35:36+03:30"}]
---

# How to continue an AI chat in a new chat

Before starting a new AI chat, write down the task ID, the latest decision for that task and the message that supports it. Check for a later change or stop. Ask the new assistant to repeat the decision before it drafts anything.

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Two prompts and a worked example

Replace [ID] in both prompts with a short, non-sensitive label. Copy the first prompt into the old chat. Check its answer against the original messages, then paste the checked note below the second prompt in the new chat.

## 1 · In the old chat

Prepare a handoff for [ID] only. State the goal, what is finished and the limits still in force. Quote the latest decision for this ID with its author and date or message number. Show what it replaced. Mark any stop or unresolved choice. If you cannot find the source, say so. Do not guess or take action.

## 2 · In the new chat

Read the note below as background for [ID]. Tell me which decision is current, which message supports it and what remains open. If the ID or source is missing, two instructions conflict or the task is on hold, stop and ask one question. Otherwise suggest one next step. Wait for my confirmation.

## Write the note offline

Unzip the download and open handoff-en.html in a browser. Fill in one task at a time and review the note before copying it. The file works offline. Remove names, private details and credentials before sharing anything. [Note builder and prompts (ZIP)](https://a-samadi.com/tools/ai-chat-handoff/Samadi-Chat-Handoff-1.0.zip)

## Which cover should the printer use?

The coordinator picked blue for P14 in message 2. In message 4 the coordinator changed P14 to red. Message 6 mentions blue stock. Message 7 asks for red on P19. Message 8 asks what to print for P14. Which message belongs in the handoff?

Show the checked note

P14 · Red for the proof. The coordinator’s message 4 replaces blue in message 2. Message 7 gives the same color for a different job. Citing it would give the right answer for the wrong reason.

A stop and a missing decision need different notes. In workshop W31 the coordinator withdrew the room approval in message 5. Keep the booking on hold. In quote Q82 one version has no language decision at all. Ask which language to use.

## Are the last three messages enough?

In Ahmadreza Samadi’s eight fictional chats, the last three messages included the deciding instruction in two cases. The last five included it in five. Seven messages covered all seven cases with a decision. One chat never had one.

This counts visible instructions. It does not measure AI memory or the accuracy of these prompts. The three languages use the same eight cases. A different conversation may need more history.

Each chat has eight messages. For each of the eight possible lengths, check whether the final messages include the coordinator’s latest instruction for the requested ID. In the CSV, 1 means the message is present. NONE means there was no decision anywhere in that chat.

[64 checks (CSV)](https://a-samadi.com/tools/ai-chat-handoff/decision-windows.csv) · [Original conversations and answer key](https://a-samadi.com/studies/ai-instruction-test/) · [Python calculation](https://github.com/ahmadreza-smdi/ahmadreza-smdi.github.io/blob/main/scripts/build_chat_handoff.py)

[Why an AI can miss earlier details](https://a-samadi.com/writing/why-ai-loses-earlier-chat-context.html) · [More evaluation tools](https://a-samadi.com/tools/)
