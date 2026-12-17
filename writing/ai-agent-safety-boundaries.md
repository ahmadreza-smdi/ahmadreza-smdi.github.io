---
canonical: "https://a-samadi.com/writing/ai-agent-safety-boundaries.html"
language: "en"
title: "AI agent permissions for a small business"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & Technical Lead, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/writing/ai-agent-safety-boundaries.html#article", "datePublished": "2026-09-29", "dateModified": "2026-12-17T14:38:20+03:30"}, {"entity": "https://a-samadi.com/writing/ai-agent-safety-boundaries.html", "dateModified": "2026-12-17T14:38:20+03:30"}]
---

Explainer · AI agents and permissions

# AI agent permissions for a small business

Set AI agent permissions for one job at a time. Allow the agent to read the minimum records it needs and draft a proposed change, then require a separate authorised person to release anything that spends money, changes access or makes a promise. [[Source 1]](https://nvidianews.nvidia.com/news/open-agent-safety-platform)

Continue reading: [AI for property decisions](https://a-samadi.com/topics/ai-real-estate.html) · [Signature ideas](https://a-samadi.com/ideas.html)

By [Ahmadreza Samadi](https://a-samadi.com/about.html) · 29 September 2026

Updated 17 December 2026

## At a glance

Before giving an AI agent access, define which account it acts as, what data and tools it can reach, whether it can read or change things, and which actions need approval. Enforce permissions outside the model, log attempts and failures, and keep a way to revoke access. No single boundary proves an agent safe.

## What should an agent be allowed to do?

An agent can use tools to carry out steps, so the answer depends on what the connected system will accept. A refund assistant can read a return without needing a complete customer export. Use a separate identity with a short lifetime. Limit records to the current shop and order. Leave payment credentials and unrelated accounts out of reach.

Ahmadreza Samadi’s rule for AI agent permissions is to give the assistant a way to propose a change and test that it cannot approve its own proposal.

## A fictional refund rehearsal

A shop takes an order for three lamps at 40 each. One arrives damaged. The agent can look up this order, read the damage report and draft a 40 refund. Let the order service reject a request for another customer’s receipt even if the message quotes the right order number. A failed lookup must leave the case pending.

The person reviewing the proposal should see the item, original price, refund history and destination. Bind approval to the exact order, amount and destination. Change 40 to 120 after approval in the test environment. The payment service should reject the change and ask for a new decision. Repeat the original request twice. Check the ledger for one refund, then revoke access and confirm even the original read fails.

Give each attempt an identifier. Record the requested action, reviewer, result and any reversal. If the test fails, disable the connection before expanding access. A small daily ceiling limits repeated mistakes but will not fix an incorrect recipient. [OWASP’s guidance on excessive agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/) explains how to limit tools, permissions and autonomy. The refund checks are my proposed acceptance test.

On 28 September, [NVIDIA announced its Open Agent Safety Platform](https://nvidianews.nvidia.com/news/open-agent-safety-platform). The announcement combines OpenShell software with a separate Sentry reference system design. It is a useful prompt to ask where an AI agent’s limits should live—and what happens if it tries to cross them.

## Why agents need more than a careful prompt

A chatbot may explain how to organize an inbox. An agent with email access might actually send, move or delete messages. The second system needs explicit limits on which account it uses, which data it can reach, which tools it may call and which actions require a person’s approval. Instructions inside a prompt are not a substitute for enforceable permissions outside the model.

## What OpenShell and Sentry do

According to NVIDIA, OpenShell is an open-source secure runtime that traces agent actions and enforces policy while the agent runs. NVIDIA says OpenShell is now broadly available. Its software boundary is intended to restrict what the agent can do even if the model asks for more.

Sentry is different: NVIDIA describes it as an out-of-band watchdog in a reference system design using BlueField-4 DPUs. It is designed to monitor agent behavior and quarantine an agent that moves outside its boundary. The announcement does not mean Sentry is installed in every AI assistant, or that every system using OpenShell also has this hardware layer.

## Which four boundaries would I check before granting access?

- Identity: Which user or service account is the agent acting as?

- Scope: Which files, messages, records and tools can it reach?

- Action: Can it only read, or can it also send, change and delete?

- Oversight: Which actions require approval, and how are attempts and failures logged?

The room-and-guard analogy is helpful: grant access to one room, then independently watch the door. But no single boundary proves an agent is safe. Teams still need task-specific tests, review paths and a way to revoke access.

## What would I test before allowing an agent to send email?

I would start with a narrow use case: let it draft a message, but require a person to approve the recipient and contents before sending. Next, test what happens when the agent reads misleading instructions inside an email, asks for a tool outside its allowed scope or retries after a denial. Only then should the team consider broader autonomy, with a measurable benefit and a clear rollback path.

## Continue the discussion

The [seven-slide Instagram carousel](https://www.instagram.com/p/Dd2G3aRCgIF/) explains these ideas visually, and the [LinkedIn document post](https://www.linkedin.com/feed/update/urn:li:activity:7510444836915916800/) discusses the boundaries in more detail. For the related question of what a connected assistant can read or change, see [Connected AI apps: access, scope and approval](https://a-samadi.com/writing/connected-ai-apps.html).

## Source

- NVIDIA Newsroom, [“NVIDIA Launches Open Agent Safety Platform to Secure Agents From Testing to Deployment”](https://nvidianews.nvidia.com/news/open-agent-safety-platform), 28 September 2026. Product capabilities above are NVIDIA’s descriptions, not an independent security evaluation.

Updated with AI assistance.

[Compare documents](https://a-samadi.com/writing/compare-two-documents/) · [When to stop](https://a-samadi.com/writing/when-not-to-use-ai/) · [Cost per task](https://a-samadi.com/writing/ai-cost-per-verified-result.html) · [First project](https://a-samadi.com/writing/start-with-the-decision.html) · [About Ahmadreza Samadi](https://a-samadi.com/about.html)
