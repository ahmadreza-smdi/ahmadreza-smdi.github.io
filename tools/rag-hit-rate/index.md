---
canonical: "https://a-samadi.com/tools/rag-hit-rate/"
language: "en"
title: "What does RAG hit rate miss? | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/tools/rag-hit-rate/#tool", "dateModified": "2026-12-29T15:25:15+03:30"}]
---

# What does RAG hit rate miss?

A buyer asks for a deposit. The $720 confirmation ranks first. The signed quote that implies $760 ranks fifth. Would your search report count the first result as a success?

In Ahmadreza Samadi’s test of 60 fictional English questions, search found at least one source for the same 58 questions at both cutoffs. Showing five results instead of three raised the number of complete files from 35 to 44.

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Prepared with AI assistance. No independent review.

## First three results

At least one source · 58 of 60

All sources · 35 of 60

## First five results

At least one source · 58 of 60

All sources · 44 of 60

## What did the extra two results add?

The two extra slots per question showed 120 more records. Only 11 belonged to the requested files. The other 109 came from different cases. For 51 questions, neither extra result supplied a missing source.

Ask the supplier for the ranked record IDs and a list of the sources each question needs. Check how often a larger result list completes the file and how much unrelated material it adds.

[Download all 15 comparisons (CSV)](https://a-samadi.com/tools/rag-hit-rate/depth.csv) · [Test your own rankings](https://a-samadi.com/tools/rag-hit-rate/#calculator)

## Why did the signed quote matter?

In P1108 the signed quote calls for 20% of $3,800. The $760 calculation conflicts with the $720 booking confirmation. With three results the buyer can see only the confirmation. With five the buyer can see both and ask which amount applies.

[What if the AI quotes both amounts but gives no clear warning?](https://a-samadi.com/tools/ai-document-sample/#amounts)

## Compare two result limits offline

Extract the ZIP and open Compare.html. Choose two limits or paste anonymous IDs for your own questions. The checker shows which files became complete. It uses the order you supply and runs on your device.

[Download the comparison tool, data and Python code (ZIP)](https://a-samadi.com/tools/rag-hit-rate/Samadi-Retrieval-Depth-1.0.zip)

## What counts as a complete file?

Retrieval-augmented generation (RAG) brings records to a model before it answers. Here, a hit means the search returned any source in the case key. A complete file includes every listed source, even if other records appear too. Some records may repeat information.

The published order sorts equal scores by document ID. Reversing that order changes the gain from 9 complete files to 10 because one weekly brief moves outside the first three results. The five-result total stays at 44.

We chose these cutoffs after inspecting one SQLite BM25 ranking of 144 fictional business records. The test covers retrieval only. It cannot tell us whether an answer was accurate, whether each record was necessary or how often a supplier would make a mistake.

[Read the retrieval study on GitHub](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/retrieval-v1.0.0/retrieval/README.md) · [Inspect the ranked records](https://github.com/ahmadreza-smdi/ai-document-conflicts/blob/retrieval-v1.0.0/retrieval/bm25.trec) · [See the original document study](https://a-samadi.com/studies/ai-document-conflicts/)
