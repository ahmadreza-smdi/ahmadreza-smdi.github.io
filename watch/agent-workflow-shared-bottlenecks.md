---
canonical: "https://a-samadi.com/watch/agent-workflow-shared-bottlenecks.html"
language: "en"
title: "AI agents in a queue | Dispatch library film"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & Technical Lead, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/assets/writing/agent-workflow-shared-bottlenecks/film.mp4#video", "uploadDate": "2026-11-01T21:00:17+03:30"}, {"entity": "https://a-samadi.com/watch/agent-workflow-shared-bottlenecks.html#webpage", "dateModified": "2026-12-15T11:42:09+03:30"}]
---

# Watch Mina’s AI helpers wait for one key

Follow Mina’s helpers through the fictional dispatch library. They can prepare work together, but each one needs the same key. Use the chapter on ordering writes to see what has to happen in sequence. [Ordering writes by reference (0:51)](https://a-samadi.com/watch/agent-workflow-shared-bottlenecks.html?t=51.388)

Original fictional animation with synthetic English narration and English captions. The narration is not Ahmadreza Samadi’s recorded voice. The library, people and helpers are an analogy, not GitHub’s interface or a measured performance test.

Read the English film transcript

Mina runs a fictional dispatch library. Her team just added AI helpers, and they can all prepare work at the same time. Each helper writes its own labelled working version. But to file anything, they all need the same oversized key, so one card goes

in at a time. Add more helpers, and the lock doesn’t open any faster. The queue just grows. In software, a repository stores a project’s versions. A branch, or reference, is a named pointer to one of those versions. Mina’s library is our analogy for

that. GitHub’s engineers describe a similar bottleneck in their Git storage. Writes to a repository were ordered as one, and each write waited for several round trips between distant data centres. GitHub says the shift toward AI agents shaped this work. Its redesign moves the

ordering to individual references, so updates to unrelated references can proceed independently. In Mina’s library, each independent shelf gets its own key. Helpers working on different shelves stop waiting for each other. But two cards for the same shelf still pass one numbered gate, in

order, so nobody sees an older version after a newer one. GitHub presents this as evolving architecture, with internal tests. It isn’t a promise that every team’s agents will run faster. So before you add more agents, map the work. What truly has to happen

in order? What can run on its own? Then measure the whole workflow, not the number of helpers. More helpers only help when the work isn’t waiting on one key. Ahmadreza Samadi. More at a-samadi.com

By [Ahmadreza Samadi](https://a-samadi.com/about.html). [Explanation and sources](https://a-samadi.com/writing/agent-workflow-shared-bottlenecks.html).

[Watch two assistants share repair notes](https://a-samadi.com/watch/ai-agents-shared-notebook.html)
