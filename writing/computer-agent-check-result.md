---
canonical: "https://a-samadi.com/writing/computer-agent-check-result.html"
language: "en"
title: "How to check whether an AI agent completed a task"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & Technical Lead, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/writing/computer-agent-check-result.html#article", "datePublished": "2026-10-25T01:30:44+03:30", "dateModified": "2026-12-20T20:17:56+03:30"}, {"entity": "https://a-samadi.com/writing/computer-agent-check-result.html", "dateModified": "2026-12-20T20:17:56+03:30"}, {"entity": "https://a-samadi.com/assets/writing/computer-agent-check-result/film.mp4#video", "uploadDate": "2026-10-24T21:00:08+03:30"}]
---

# How to check whether an AI agent completed a task

Check the result in the application before letting an AI agent repeat a step. A click shows what the agent tried to do. Only the saved record or another reliable confirmation tells you whether the job finished.

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 2026-10-25 · Updated 20 December 2026

English animated explainer with synthetic narration and English captions. Nora, the parcel studio, its characters and interface are fictional. The studio is an analogy for checking computer-agent results, not an actual shipment, live product test or claim of affiliation with Anthropic.

## How the loop works

Anthropic describes a computer-use loop: the model requests an action, the application executes it, and observations return to the model. Its documentation warns that the model may assume an outcome without checking. This screenshot-based design does not describe every web agent. [Anthropic: Computer use tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool) (opened 28 October 2026)

## Observe, act, verify

Our original check is observe → act → verify. Observe the current state, not an old picture. Act on a clear target. Verify the actual draft and visible status afterwards. A tool saying it ran a click is different evidence from a completed label.

[Check the saved appointment against both replies in this booking example.](https://a-samadi.com/studies/ai-booking-confirmations/)

## When the result is unclear

When the result is unclear, inspect the current state and replan rather than blindly repeating a potentially consequential action. Separate approval for consequential actions is our recommended control, not a guarantee that an agent already has it.

## Limits

Characters and interface are fictional. This machine-assisted, source-checked explanation makes no measured reliability, human fact-check or native-speaker-review claim. It is not an observed shipment or a product test.

## What if the label never appears?

In the fictional parcel studio, Nora asks the agent to prepare a label. A panel moves before the click arrives. Open the order in the dispatch system and check for a saved label and its tracking number. If a label already exists, display it. If the system is still processing the request, wait. If the state is unknown, keep the job pending. A second click could create a second label. Ahmadreza Samadi recommends checking the order record before a computer agent repeats an action.

[Decide what an AI agent may do](https://a-samadi.com/writing/ai-agent-safety-boundaries.html)

Revised 17 December 2026 with AI assistance.

## Sources

- [Anthropic: Computer use tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool) (opened 28 October 2026)

[Watch this film on its dedicated page](https://a-samadi.com/watch/computer-agent-check-result.html)

[Watch the invoice approval example](https://a-samadi.com/watch/ai-agent-permissions-ability-authority.html)
