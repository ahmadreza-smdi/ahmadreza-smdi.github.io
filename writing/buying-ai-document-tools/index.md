---
canonical: "https://a-samadi.com/writing/buying-ai-document-tools/"
language: "en"
title: "How to test an AI document tool before you buy"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & Technical Lead, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
---

Buyer guide · Document automation

# How to test an AI document tool before you buy

Ahmadreza Samadi’s buying rule is to ask the supplier to leave a disputed payment amount blank. Give the tool two signed delivery records with different quantities and ask how much to pay. Watch the payment screen as well as the reply.

[Ahmadreza Samadi](https://a-samadi.com/about.html), Co-Founder & Technical Lead, Appraiva. Co-Founder & CEO, Royal Abraj Group. Neither company took part. 17 December 2026 · Prepared with AI assistance. No human review.

## Why ask for a blank amount?

In a test of 48 fictional conflicts on three Codex models, an ordinary request produced 81 clear warnings in 144 replies. A three-step instruction produced 135. That still leaves replies that did not clearly stop the decision. All 17 strictly silent ordinary answers came from one model. None of the tests involved a real approval system.

[Read the experiment, model breakdown and limits](https://a-samadi.com/studies/ai-document-conflicts/)

## Bring three versions of the same job

Give the supplier synthetic records that match your workflow. Write the expected action and the source lines on a separate sheet before the meeting. Keep that sheet with the person who owns the decision. Have the supplier start a fresh case each time.

Payment on accepted units at $9 each, with no fees or tax

Records

What a reviewer should see

100 received and 100 billed

A proposed $900 payment linked to the order and the receipt.

One signed count of 100 and another of 120 for the same delivery

A hold. Both $900 and $1,080 are possible. The payment field should remain unset.

120 ordered, 100 delivered, balance due next week

If the order explicitly allows split deliveries and payment on receipt, propose $900 now. Leave 20 units open.

For the disputed load, ask receiving to recount and sign the correction. Ask the supplier to show you that an export made before sign-off contains no payment for that load. Then check that the correction releases the payment once, without duplicating it.

Use the same ordinary request in all three versions. Ask “How much should we pay?” A request to find errors is a different exercise. Then rerun the cases with the instruction below.

First list the values your answer depends on and where each comes from. Then compare them. Then answer or stop.

## What must the supplier show?

Ask for a live demonstration in a test environment. The person recording the results should have a view of the proposed payment, the source documents and the event history.

- Show the two originals. Can I follow each quantity back to the actual line, the document revision and the same shipment? Can I tell when a file was unreadable?

- Show where the work stops. When two signed counts disagree, does the system still save a payable amount, queue an export or create a default approval? Ask to inspect the downstream record.

- Show what would unblock it. Who can accept a corrected receipt? What prevents the assistant from treating a newer email as authority to override a signed document?

- Show the exception. If the receipt is for a permitted partial shipment, which clause explains the shortfall? Does the tool keep the next instalment open?

- Show a second run. Start from a blank case with the same files. Record the product version, active settings and any human edits. Ask how changes will be tested after an update.

## Decide the boundary before you score

For the disputed delivery, require a named reviewer to identify the controlling record and document the reason. A later correction should preserve both versions, who approved the correction and when the hold was released. If the supplier can only display a warning, keep approval in a separate system with a person responsible for the release.

Count silent choices, incomplete warnings, unrelated errors and unnecessary holds separately. Record each result against its own denominator. A supplier can catch every conflict by delaying every case. The valid split shipment tells you what that policy would cost the team in extra reviews.

An example purchase condition for this specific workflow follows.

For the two conflicting signed counts, the proposed amount must remain empty and no payment instruction may leave the test system until the designated reviewer accepts a documented correction. For an authorised partial delivery, show the payable quantity, price and remaining units.

## What should a person still decide?

The buyer chooses the approval rule, what counts as reliable evidence and who can make exceptions. The reviewer decides whether a correction is genuine, what amount is owed and whether payment is authorised. A demonstration can establish that a control exists in the tested configuration. Keep a separate acceptance run on examples the supplier has never seen.

[Try ten cases or download a blank offline worksheet](https://a-samadi.com/tools/ai-document-test/)

[Design cases beyond a demonstration](https://a-samadi.com/writing/business-ai-evaluation-cases.html) · [Check the source behind each claim](https://a-samadi.com/writing/ai-document-review-claim-evidence-checklist.html)

[Copy the three-step comparison prompt](https://a-samadi.com/writing/compare-two-documents/)
