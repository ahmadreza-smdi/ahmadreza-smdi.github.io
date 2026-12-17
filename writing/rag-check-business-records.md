---
canonical: "https://a-samadi.com/writing/rag-check-business-records.html"
language: "en"
title: "Why a RAG chatbot can quote an outdated price"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & Technical Lead, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/writing/rag-check-business-records.html#article", "datePublished": "2026-10-22T10:01:41+03:30", "dateModified": "2026-12-17T14:55:59+03:30"}, {"entity": "https://a-samadi.com/writing/rag-check-business-records.html", "dateModified": "2026-12-17T14:55:59+03:30"}, {"entity": "https://a-samadi.com/assets/writing/rag-check-business-records/film.mp4#video", "uploadDate": "2026-10-22T10:00:22+03:30"}]
---

# Why a RAG chatbot can quote an outdated price

A RAG chatbot can give an outdated price when it retrieves a relevant document from the wrong period. Open the cited record and check which approved version covers the customer’s transaction date.

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 2026-10-22 · Updated 17 December 2026

English film with synthetic narration and English captions. Leila, the hotel, the helper and the documents are fictional. Original animation, not footage of a real hotel, a product test or a real price quotation.

## How retrieval helps

Retrieval-augmented generation, or RAG, supplies external material to a model before it drafts an answer. Microsoft describes retrieval, added context and generation. Anthropic explains how isolated document chunks can lose context. Retrieval can help; it does not guarantee a correct answer. [Microsoft: Retrieval augmented generation (RAG) and indexes in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/retrieval-augmented-generation) (opened 28 October 2026) [Anthropic: Introducing Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval) (19 September 2024; opened 28 October 2026)

## Record, date, answer

Our practical check is record → date → answer. Record: can you open the exact supporting passage? Date: is this the currently approved version, rather than merely a recently retrieved file? Answer: does that passage actually support this quote and its conditions?

## When the evidence is missing

For the fictional hotel, a useful response names the approved sheet and relevant conditions. If that record is missing, pause the quote and say what is missing. Do not turn a search result into invented certainty.

## Limits

This framework is an editorial decision aid, not a benchmark or a security guarantee. A citation is a route to evidence, not proof of every generated sentence. This machine-assisted article has source checks; it does not claim human fact-checking.

## Which date should you check?

Suppose a hotel updates room prices in June for bookings made from July. A guest books in June for an August meeting. Look up whether the tariff follows the booking date or the date of the event. The newest file by upload time might be a corrected copy of January’s sheet. Ahmadreza Samadi recommends checking the effective period of the retrieved record before letting a RAG answer become a customer quote. If neither version says which date controls, ask the rate owner.

[When to stop a workplace AI decision](https://a-samadi.com/writing/when-not-to-use-ai/)

Revised 17 December 2026 with AI assistance.

## Sources

- [Microsoft: Retrieval augmented generation (RAG) and indexes in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/retrieval-augmented-generation) (opened 28 October 2026)

- [Anthropic: Introducing Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval) (19 September 2024; opened 28 October 2026)

[Watch this film on its dedicated page](https://a-samadi.com/watch/rag-check-business-records.html)

[Watch Noor check the delivery date](https://a-samadi.com/watch/structured-output-source-checks.html)

[Ask a supplier to demonstrate a disputed decision](https://a-samadi.com/writing/buying-ai-document-tools/)
