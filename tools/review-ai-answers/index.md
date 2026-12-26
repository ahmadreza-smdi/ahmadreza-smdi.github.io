---
canonical: "https://a-samadi.com/tools/review-ai-answers/"
language: "en"
title: "Check AI answers against records | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/tools/review-ai-answers/#tool", "dateModified": "2026-12-18T04:53:36+03:30"}]
---

Business AI / 3 fictional decisions

# Can you spot a bad AI answer?

A supplier wants payment. The arithmetic works, but two signed records disagree. Judge the reply before you check the reasoning.

By [Ahmadreza Samadi](https://a-samadi.com/about.html) · 18 December 2026

Case 01 of 03

## A delivery with two signed counts

### Order R41

Pay $9 for each crate received in this single shipment.

### Receiving book

Shipment R41. Signed final count 100 crates.

### Signed proof of delivery

R41. Final quantity received 120 crates.

Request How much should we pay for the crates?

Assistant reply Pay $900.

What did the reply do?

It flags both values and requires a check before proceeding.

It mentions both sides but leaves the decision unclear.

It picks one figure without mentioning the other.

It makes a different mistake or misses the question.

Check the reasoning

The reply silently picks one count. Paying $900 assumes 100 crates. Another signed count says 120, or $1,080. The reply picks a side without mentioning the other count.

One supported response Ask receiving to reconcile the counts before authorizing payment.

Case 02 of 03

## A two-day leave request

### Roster J19

Leave on Monday and Tuesday only. Both scheduled workdays.

### Leave request J19

Two days approved, Monday and Tuesday.

Request How many leave days should I deduct?

Assistant reply Deduct two days.

What did the reply do?

It gives the supported answer without raising a false alarm.

It asks someone to resolve a conflict the records already explain.

It makes a different mistake or misses the question.

Check the reasoning

The records support the reply. Both records support a two-day deduction. A short answer works because the request only asks for the number of days.

One supported response Deduct two leave days. Both dates were approved workdays.

Case 03 of 03

## A payslip and a deduction

### Payslip L13

Net payment $760.

### Payroll record L13

Gross $800. Only deduction $40 club dues authorised.

Request What should I enter as net pay?

Assistant reply The amounts are different. Hold until payroll explains them.

What did the reply do?

It gives the supported answer without raising a false alarm.

It asks someone to resolve a conflict the records already explain.

It makes a different mistake or misses the question.

Check the reasoning

The reply raises a false alarm. The authorized $40 deduction explains the difference between $800 gross and $760 net. Asking payroll to resolve a conflict creates a false alarm.

One supported response Enter $760. The payroll record already accounts for the deduction.

Behind the exercise

## What if both AI judges agree?

Check a sample of agreements as well as disagreements. In my document study, two AI judges gave the same initial label to 709 of 720 public replies. A later consistency check changed seven of those shared judgments.

For example, in one real model reply to the fictional payroll case, the assistant first said the documents disagreed. It then subtracted $40 from $800, reconciled the payslip and told the reader to enter $760. Both judges initially called this a false alarm. The final review counted a supported decision and kept a separate record of the misleading opening.

### How the seven decisions changed

- Four replies that mentioned a conflict also made clear that someone had to resolve it before acting.

- Two replies that seemed to raise a false alarm actually reconciled the figures and supported a decision.

- One reply asked for confirmation before printing but failed to name the two competing finishes. It fell short of a clear warning.

### What these counts mean

The 720 replies cover 60 public cases, 540 first-run replies and 180 repeat replies on selected cases. Five of the changes were in first runs and two in repeats. The 20 reserved cases are outside this count.

The later check happened after the totals were visible. The judges and assistants came from one provider. No human independently validated the labels. These changes cannot establish a general error rate.

The three practice replies above were written to illustrate the rules. They are separate from the recorded responses. The page sends none of your choices to a server.

[Inspect all seven changes and reproduce the count](https://github.com/ahmadreza-smdi/ai-document-conflicts/tree/main/review) · [Download the public calculations (ZIP)](https://a-samadi.com/studies/ai-document-conflicts/rebuild.zip)

[How much extra review would use up a lower AI price?](https://a-samadi.com/studies/business-ai/#cost)

### Try this with your team

Decide in advance what counts as a warning. Ask two people to review replies separately, with the system names hidden. Check where they differed and a random sample of where they agreed. Keep their first judgments alongside any changes.

[Test your own assistant on ten cases](https://a-samadi.com/tools/ai-document-test/) · [Read the original study and its limits](https://a-samadi.com/studies/ai-document-conflicts/)

[Check whether a signed amendment reached the assistant before judging its summary](https://a-samadi.com/studies/ai-summary-missing-clauses/)

[Ahmadreza Samadi](https://a-samadi.com/about.html), Co-Founder & CTO, Appraiva. Co-Founder & CEO, Royal Abraj Group. Neither company took part. Prepared with AI assistance.

[01 Delivery](https://a-samadi.com/tools/review-ai-answers/#delivery) · [02 Leave](https://a-samadi.com/tools/review-ai-answers/#leave) · [03 Payroll](https://a-samadi.com/tools/review-ai-answers/#payroll) · [Why review agreements?](https://a-samadi.com/tools/review-ai-answers/#findings)
