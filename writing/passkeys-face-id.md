---
canonical: "https://a-samadi.com/writing/passkeys-face-id.html"
language: "en"
title: "Passkey vs Face ID: What Does the Website Check?"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi"}
dates: [{"entity": "https://a-samadi.com/writing/passkeys-face-id.html#article", "datePublished": "2026-09-28", "dateModified": "2026-12-07T17:23:26+03:30"}, {"entity": "https://a-samadi.com/writing/passkeys-face-id.html", "dateModified": "2026-12-15T01:44:23+03:30"}]
---

Wait, That’s Tech? · Everyday technology

# How passkeys work: why Face ID is not your password

A passkey is the credential the website checks. Face ID can be the local check that lets your device use it. The device proves it can use the private key, and the site verifies that proof with the public key. The site receives neither your face scan nor your private key. [[Source 1]](https://support.apple.com/en-us/102195) [[Source 2]](https://www.w3.org/TR/webauthn-3/)

Continue reading: [Tech, explained](https://a-samadi.com/topics/tech-explained.html) · [Signature ideas](https://a-samadi.com/ideas.html)

By [Ahmadreza Samadi](https://a-samadi.com/about.html) · 28 September 2026

Updated 7 December 2026

## At a glance

Passkeys protect the sign-in path, but they do not make every message, recovery process or compromised device safe. Some sync through a provider; others stay on a device or security key, so check how yours is stored and recovered.

## What does the website receive?

When you register a passkey, a public key is associated with your account. During sign-in, the service sends a fresh challenge. Your authenticator signs it with the corresponding private key, and the service checks the signature using the public key. The website does not receive your face scan or the private key.

## What does Face ID do?

Face ID, a fingerprint, or a device PIN can authorize local use of the credential. The familiar gesture approves use of the credential; the cryptographic exchange is the sign-in. Which method appears depends on your device and passkey provider.

## Why does this help against phishing?

WebAuthn credentials are scoped to a relying party. The browser and authenticator enforce the relevant website identity, so a lookalike login page cannot simply ask you to type the same password. This protects the sign-in path; it does not make every message, recovery process, or compromised device safe.

## What if I lose my phone?

Some passkeys sync through a provider; others stay on a device or security key. Recovery therefore depends on how your passkey was created and stored. Check your provider's recovery options before relying on a single device.

## The product lesson

A useful sign-in explanation should distinguish the gesture from the proof. In my visual explainer, the key moment is the handoff: the website gets a signature it can verify. That is easier to understand than treating a face scan as a password.

## Watch the original explainer

This article accompanies my published visual explainer. The social posts are in English.

[Watch on Instagram · @ahmadreza.samadi](https://www.instagram.com/reel/DdwUJcKsG4T/) · [Watch on YouTube](https://www.youtube.com/shorts/ZX-1YGds5YI) · [Read the LinkedIn post](https://www.linkedin.com/feed/update/urn:li:activity:7509630598253084672/)

## Separate sign-in from the next access decision

For the next question—what an assistant can read or change after you connect an app—read [connected AI apps: access, scope and approval](https://a-samadi.com/writing/connected-ai-apps.html). For the separate question of browsing privacy, see [what private browsing does and does not hide](https://a-samadi.com/writing/incognito-private-browsing.html).

[Where to put the approval step before an AI agent acts](https://a-samadi.com/writing/ai-agent-safety-boundaries.html)

## Sources

- [FIDO Alliance: passkeys](https://fidoalliance.org/passkeys/)

- [Apple: security of passkeys](https://support.apple.com/en-us/102195)

- [W3C: Web Authentication](https://www.w3.org/TR/webauthn-3/)
