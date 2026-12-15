---
canonical: "https://a-samadi.com/writing/connected-ai-apps.html"
language: "en"
title: "What can a connected AI app read or change?"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi"}
dates: [{"entity": "https://a-samadi.com/writing/connected-ai-apps.html#article", "datePublished": "2026-09-25", "dateModified": "2026-12-15T02:39:58+03:30"}, {"entity": "https://a-samadi.com/writing/connected-ai-apps.html", "dateModified": "2026-12-15T02:39:58+03:30"}]
---

Explainer · AI assistants and permissions

# Connected AI apps: access, scope and approval

Connecting an app lets an AI assistant use the account and permissions you approve. A calendar connection might let it find tomorrow’s meeting. Creating one is a separate action. Before you connect, check which actions the app supports and when it will ask for confirmation. [[Source 1]](https://blog.google/innovation-and-ai/products/gemini-app/new-connected-apps-gemini/) [[Source 2]](https://help.openai.com/en/articles/11487775-connected-apps-in-chatgpt)

By [Ahmadreza Samadi](https://a-samadi.com/about.html) · 25 September 2026

Updated 15 December 2026

## At a glance

Connecting an app gives an AI assistant access within a specific account, permission scope and integration. Reading information is different from creating, editing, sending or deleting it; supported actions and confirmation rules vary. Before connecting, check which account is used, what can be read or changed, when approval is required and how to revoke access.

AI assistants are connecting to more of the tools people use every day: calendars, email, files, notes and task lists. On 23 September 2026, [Google announced a new wave of Connected Apps for Gemini](https://blog.google/innovation-and-ai/products/gemini-app/new-connected-apps-gemini/), and [OpenAI documents a similar capability in ChatGPT](https://help.openai.com/en/articles/11487775-connected-apps-in-chatgpt). The feature is useful, but the single word “connect” hides several separate decisions.

## What is a connected app?

A connected app is an authorized path between an AI assistant and another service. Instead of copying your meetings into a chat, you let the assistant look them up through the account and access you approve. Ask “what is on my calendar tomorrow?” and a supported calendar connection can answer without you pasting every event.

Without that connection, the assistant cannot look up that app’s information through the integration. With it, the assistant can use the app within the limits of that particular integration.

## Can an assistant that reads a meeting also create one?

The most useful distinction is between reading and acting. Finding a meeting is different from creating one. Summarizing a document is different from editing it. Some integrations only read; others can also take supported actions, and many ask for confirmation first.

A connector’s existence does not mean an assistant can do everything in that app. OpenAI’s documentation says the available data and actions depend on the app, the access granted when you connect, and any workspace controls. No announcement promises that every app can both read and write.

## Which four boundaries limit what an assistant can do?

- The account. Which account did you connect, personal or work? The assistant can only reach what that account can reach.

- The scope. What access did you grant at connection time? Read-only access and permission to make changes are different grants.

- The integration. What does this specific connector support? Two apps in the same category can offer very different capabilities.

- The approval rules. When does the assistant ask before acting? A clear confirmation step matters most for anything that sends, deletes or changes records.

## How a request moves through a connected app

From a product architecture point of view, I think about four checkpoints:

- Understand the user’s request.

- Select the connected tool only if it is needed.

- Check the account, scope and supported capability.

- Return information, or follow the approval rules for a supported action.

Each checkpoint is a place where a well-designed system can stop, ask or explain. That is what makes an integration trustworthy enough for real work.

## Three questions to ask before you connect any app

- Which account? Make sure it is the one you intend to use for this task.

- What can it read? Know which records, files or messages become available.

- What can it change? Find out whether it can create, edit, send or delete, and when it asks first.

Also check how to revoke access. Connect for a clear purpose, review access from time to time, and confirm before anything changes. These habits keep the benefit without the surprise.

## What this means for teams building AI products

For product and engineering teams, the same boundaries are design decisions. Request the narrowest access the use case needs, make the difference between reading and acting visible to the user, and treat the approval step as part of the product rather than an afterthought. Clear use cases and clear boundaries make integrations more useful, not less.

## Continue the discussion

I covered this topic in a [seven-page technical LinkedIn document](https://www.linkedin.com/feed/update/urn:li:activity:7509187433587085312/) for product and engineering readers and a [plain-language Instagram carousel](https://www.instagram.com/p/DdtLTQyiusi/). For a related question about the economics of AI work, read [AI cost per accepted result](https://a-samadi.com/writing/ai-cost-per-verified-result.html), or see how a [dedicated AI decision model](https://a-samadi.com/writing/jev-ai-decision-model.html) fits into a workflow.

## Define the action before the access

Use the [decision worksheet](https://a-samadi.com/tools/before-you-build-ai.html) to write down the next action and the evidence it needs. For the related questions of identity, permissions and oversight, continue with [boundaries for AI agents](https://a-samadi.com/writing/ai-agent-safety-boundaries.html). These are planning resources, not a certification that a particular connection is safe.

## Sources

- Google, [“A new wave of Connected Apps is rolling out to Gemini”](https://blog.google/innovation-and-ai/products/gemini-app/new-connected-apps-gemini/), 23 September 2026.

- OpenAI Help Center, [“Connected apps in ChatGPT”](https://help.openai.com/en/articles/11487775-connected-apps-in-chatgpt), checked 25 September 2026.

[AI agents: ability is not authority](https://a-samadi.com/writing/ai-agent-permissions-ability-authority.html)
