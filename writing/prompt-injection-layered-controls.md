---
canonical: "https://a-samadi.com/writing/prompt-injection-layered-controls.html"
language: "en"
title: "How to limit prompt injection from uploaded documents"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & Technical Lead, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/writing/prompt-injection-layered-controls.html#article", "datePublished": "2026-10-27T21:00:00+03:30", "dateModified": "2026-12-17T14:55:59+03:30"}, {"entity": "https://a-samadi.com/writing/prompt-injection-layered-controls.html", "dateModified": "2026-12-17T14:55:59+03:30"}, {"entity": "https://a-samadi.com/assets/writing/prompt-injection-layered-controls/film.mp4#video", "uploadDate": "2026-10-27T21:00:39+03:30"}]
---

# How to limit prompt injection from uploaded documents

Limit indirect prompt injection by keeping file contents separate from permissions. Give a document reader only the tools it needs and require independent approval before it can send data or change a record.

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 2026-10-27 · Updated 17 December 2026

English animated explainer with synthetic narration and English captions. Asha, the theatre, supplier documents and hidden note are fictional teaching devices. The gates illustrate our practical checklist, not a real security deployment or a proven prevention system. No usable attack instructions are shown and no Anthropic affiliation is claimed.

## The situation

Asha asks an assistant to summarise three supplier documents. A hidden note tries to climb into the director’s chair. The theatre is an analogy: the supplier’s document is material for the task, while the user’s request defines what the assistant should do.

## What the source supports

Anthropic’s research, published on 24 November 2025 and checked on 22 October 2026, describes prompt injection as hostile instructions within material an AI processes. It discusses model training, screening classifiers and expert red teaming, while stating that browser agents remain vulnerable. Red teaming tests the system; it is not a person approving each user action. [Anthropic: Mitigating the risk of prompt injections in browser use](https://www.anthropic.com/research/prompt-injection-defenses) (24 November 2025; opened 28 October 2026)

## Three practical questions

Our original checklist asks: which tools can the assistant reach, what checks apply to incoming documents, and which consequential actions wait for a person? In the fictional theatre these become a smaller key ring, a screen for outside notes and a checkpoint before sending, paying or deleting. Make the approval describe the actual action and its destination.

## Limits

These are layered precautions, not a guarantee. The theatre, supplier papers, assistant and hidden note are fictional; no real attack or usable payload appears. The checklist is our practical interpretation, not a tested product or a measured security outcome. The film does not claim immunity, attack rates or affiliation with Anthropic.

## What should a supplier file be allowed to do?

Consider a fictional purchase request. A supplier document contains an instruction to forward the comparison to a new recipient. The reader can report that sentence to the buyer. It should have no authority to add an address or send a message. Test the restriction with a harmless example in a separate environment and confirm that no message leaves. Ahmadreza Samadi recommends checking the permission in the sending system even if the assistant appears to ignore the embedded instruction.

[Decide what an AI agent may do](https://a-samadi.com/writing/ai-agent-safety-boundaries.html)

Revised 17 December 2026 with AI assistance.

## Sources

- [Anthropic: Mitigating the risk of prompt injections in browser use](https://www.anthropic.com/research/prompt-injection-defenses) (24 November 2025; opened 28 October 2026)

[Watch this film on its dedicated page](https://a-samadi.com/watch/prompt-injection-layered-controls.html)
