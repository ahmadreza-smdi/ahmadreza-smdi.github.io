---
canonical: "https://a-samadi.com/writing/ai-agent-safety-boundaries.html"
language: "en"
title: "AI Agent Safety: What Access Should an Agent Have?"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi"}
dates: [{"entity": "https://a-samadi.com/writing/ai-agent-safety-boundaries.html#article", "datePublished": "2026-09-29", "dateModified": "2026-12-07T17:23:26+03:30"}, {"entity": "https://a-samadi.com/writing/ai-agent-safety-boundaries.html", "dateModified": "2026-12-07T17:23:26+03:30"}]
---

Explainer · AI agents and permissions

# AI agent safety: boundaries before actions

Give an AI agent only the access needed for a specific task. Define its account, the data and tools it can reach, what it may change and when a person must approve an action. Enforce those permissions outside the model, record attempts and keep a way to revoke access. [[Source 1]](https://nvidianews.nvidia.com/news/open-agent-safety-platform)

Continue reading: [AI for property decisions](https://a-samadi.com/topics/ai-real-estate.html) · [Signature ideas](https://a-samadi.com/ideas.html)

By [Ahmadreza Samadi](https://a-samadi.com/about.html) · 29 September 2026

Updated 7 December 2026

## At a glance

Before giving an AI agent access, define which account it acts as, what data and tools it can reach, whether it can read or change things, and which actions need approval. Enforce permissions outside the model, log attempts and failures, and keep a way to revoke access. No single boundary proves an agent safe.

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
