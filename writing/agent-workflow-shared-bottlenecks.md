---
canonical: "https://a-samadi.com/writing/agent-workflow-shared-bottlenecks.html"
language: "en"
title: "Why adding more AI agents can leave a workflow slow"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & Technical Lead, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/writing/agent-workflow-shared-bottlenecks.html#article", "datePublished": "2026-11-03T19:07:36+03:30", "dateModified": "2026-12-17T14:55:59+03:30"}, {"entity": "https://a-samadi.com/writing/agent-workflow-shared-bottlenecks.html", "dateModified": "2026-12-17T14:55:59+03:30"}, {"entity": "https://a-samadi.com/assets/writing/agent-workflow-shared-bottlenecks/film.mp4#video", "uploadDate": "2026-11-01T21:00:17+03:30"}]
---

# Why adding more AI agents can leave a workflow slow

Adding AI agents cannot speed up a step that every task must pass through one at a time. Measure completed work at the shared step and the time spent waiting there before paying for more agents.

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 2026-11-03 · Updated 17 December 2026

Original fictional animation with synthetic English narration and English captions. The narration is not Ahmadreza Samadi’s recorded voice. The library, people and helpers are an analogy, not GitHub’s interface or a measured performance test.

## The situation

In a fictional dispatch library, adding more helpers does not shorten the queue: every independent task waits for the same key. The illustration asks where work must be coordinated and where it can proceed independently.

## What the source supports

GitHub’s 21 October 2026 engineering article describes adapting its Git infrastructure for agent-scale workloads. It describes changing the scope of write ordering from the whole repository to individual references, so that writes to different references can be in flight at the same time. The post says each write still experiences the cross-region latency. Work on the same reference still requires coordination; independent references need not share every wait. [[GITREF]](https://github.blog/engineering/architecture-optimization/the-bridge-to-agent-scale-git-infrastructure/)

## Practical questions

Our practical question is: what resource do these tasks share? Map the dependency before adding more agents. Separate independent work where the system supports it, retain ordering where writes can conflict, and measure the actual end-to-end result rather than counting assistants.

## Limits and disclosure

The library, keys and workers are fictional analogies. GitHub describes its own architecture; this is not a benchmark or a promise that adding agents, parallelism or infrastructure changes will speed up another business. No performance figures or customer outcomes are claimed.

## About the author

Ahmadreza Samadi — https://a-samadi.com

## How much can one reviewer finish?

In an invented dispatch office, two assistants each prepare six records an hour. One reviewer can approve eight. The queue grows by four records an hour. A third assistant increases arrivals to 18 and the backlog grows by ten, with approvals still at eight. Ahmadreza Samadi recommends measuring the cost per completed job at the slowest shared step. Check why records return for correction before increasing capacity. If the check is necessary, keep it in place.

[Calculate AI cost per accepted task](https://a-samadi.com/writing/ai-cost-per-verified-result.html)

Revised 17 December 2026 with AI assistance.

## Sources

- [GITREF](https://github.blog/engineering/architecture-optimization/the-bridge-to-agent-scale-git-infrastructure/)

[Watch two assistants share repair notes](https://a-samadi.com/watch/ai-agents-shared-notebook.html)
