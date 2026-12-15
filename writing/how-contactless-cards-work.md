---
canonical: "https://a-samadi.com/writing/how-contactless-cards-work.html"
language: "en"
title: "How Does a Tap-to-Pay Card Work Without a Battery?"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi"}
dates: [{"entity": "https://a-samadi.com/writing/how-contactless-cards-work.html#article", "datePublished": "2026-10-10T03:05:36+03:30", "dateModified": "2026-12-07T17:19:47+03:30"}, {"entity": "https://a-samadi.com/writing/how-contactless-cards-work.html", "dateModified": "2026-12-07T17:19:47+03:30"}]
---

Wait, that’s tech. · Everyday technology

# How does a contactless card work without a battery?

A contactless bank card draws power from the payment terminal’s radio field when you hold it close. The card’s antenna feeds the chip enough power to communicate, then the chip sends information back to the terminal. That brief exchange is why an ordinary contactless card needs no battery. [[Source 1]](https://nfc-forum.org/learn/what-nfc-does)

By [Ahmadreza Samadi](https://a-samadi.com/about.html) · 10 October 2026

Updated 7 December 2026

## At a glance

Original pastel rose carousel. Simplified diagrams, not product screenshots.

## Power

The reader supplies a changing magnetic field.

## Response

A coil inside the card powers its chip.

## Payment

The chip exchanges transaction data with the reader.

## Where does a contactless card get its power?

A powered payment terminal creates a short-range electromagnetic field. Bring a passive card close to it and the card can harvest energy from that field. This is part of the near-field communication behind a contactless tap.

Source: [NFC Forum: What NFC does](https://nfc-forum.org/learn/what-nfc-does)

## There is a tiny circuit inside the plastic

An antenna coil inside the card picks up the changing field. The card turns the received energy into the small electrical supply its chip needs. The drawings show that hidden antenna and chip as a simplified cutaway, not the layout of a particular bank card.

Source: [NFC Forum: What NFC does](https://nfc-forum.org/learn/what-nfc-does) · [STMicroelectronics: ST25 NFC guide](https://www.st.com/resource/en/technical_note/dm00190233-st25-nfc-guide-stmicroelectronics.pdf)

## The same nearby link carries data

The reader and chip exchange payment information. An ordinary passive chip replies by changing the electrical load it presents to the reader’s field. The reader detects those tiny changes as data. Power starts the chip; the data is the payment conversation. This is a simplified description of load modulation.

Source: [EMVCo: Communication enhancement of contactless payment devices](https://www.emvco.com/knowledge-hub/emvco-announces-communication-enhancement-of-emv-contactless-payment-devices/) · [STMicroelectronics: ST25 NFC guide](https://www.st.com/resource/en/technical_note/dm00190233-st25-nfc-guide-stmicroelectronics.pdf)

## Does holding a card near the reader mean payment is approved?

The harvested energy wakes the electronics. The payment itself is a transaction processed by the payment system. Bringing a card near a reader supplies a way to communicate; it does not mean a payment is automatically approved.

Source: [EMVCo: EMV Contactless Chip](https://www.emvco.com/emv-technologies/emv-contactless-chip/) · [EMVCo: Communication enhancement of contactless payment devices](https://www.emvco.com/knowledge-hub/emvco-announces-communication-enhancement-of-emv-contactless-payment-devices/)

## A tap is not just a fixed recording

EMV contactless payments generate a one-time security code for each transaction. This helps the system check the payment rather than relying only on a reusable static message. It is a security measure, not a promise that fraud is impossible.

Source: [EMVCo: EMV Contactless Chip](https://www.emvco.com/emv-technologies/emv-contactless-chip/)

## Why do contactless cards have to be close to the reader?

This link is designed for nearby devices, not communication across a room. Tap one card at the reader’s marked location and wait for the terminal’s result. A PIN request, approval rule or fallback to inserting the card can depend on the bank, terminal and transaction. The no-battery explanation applies to ordinary passive cards; phones and watches are different devices.

Source: [NFC Forum: What NFC does](https://nfc-forum.org/learn/what-nfc-does) · [EMVCo: EMV Contactless Chip](https://www.emvco.com/emv-technologies/emv-contactless-chip/)

## See the explanation in slides

These original diagrams explain the mechanism. The carousel is in English.

View all 9 English slides

Slide 1 / 9

Slide 2 / 9

Slide 3 / 9

Slide 4 / 9

Slide 5 / 9

Slide 6 / 9

Slide 7 / 9

Slide 8 / 9

Slide 9 / 9

[Download the English carousel PDF](https://a-samadi.com/assets/writing/how-contactless-cards-work/how-contactless-cards-work-carousel.pdf)

## Sources

Primary references checked on 10 October 2026. Product support and behavior can vary.

- [NFC Forum: What NFC does](https://nfc-forum.org/learn/what-nfc-does)

- [EMVCo: EMV Contactless Chip](https://www.emvco.com/emv-technologies/emv-contactless-chip/)

- [EMVCo: Communication enhancement of contactless payment devices](https://www.emvco.com/knowledge-hub/emvco-announces-communication-enhancement-of-emv-contactless-payment-devices/)

- [NFC Forum: NFC Technology](https://nfc-forum.org/learn/nfc-technology/)

- [STMicroelectronics: ST25 NFC guide](https://www.st.com/resource/en/technical_note/dm00190233-st25-nfc-guide-stmicroelectronics.pdf)
