---
canonical: "https://a-samadi.com/writing/how-photo-text-recognition-works.html"
language: "en"
title: "How does text recognition work in a phone photo?"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi"}
dates: [{"entity": "https://a-samadi.com/writing/how-photo-text-recognition-works.html#article", "datePublished": "2026-10-10T03:05:36+03:30", "dateModified": "2026-12-15T02:39:58+03:30"}, {"entity": "https://a-samadi.com/writing/how-photo-text-recognition-works.html", "dateModified": "2026-12-15T02:39:58+03:30"}]
---

Wait, that’s tech. · Everyday technology

# How does your phone turn text in a photo into copyable words?

Optical character recognition (OCR) finds areas of a photo that look like text and recognises patterns of letters and numbers. Your phone can then let you select and copy the words. Check the result against the photo, especially when a single digit matters. [[Source 1]](https://developers.google.com/ml-kit/vision/text-recognition/v2) [[Source 2]](https://developers.google.com/ml-kit/vision/text-recognition/v2/android) [[Source 3]](https://support.apple.com/en-ie/guide/iphone/iph37fdd714b/ios)

By [Ahmadreza Samadi](https://a-samadi.com/about.html) · 10 October 2026

Updated 15 December 2026

## At a glance

Original pastel rose carousel. Simplified diagrams, not product screenshots.

## Find

Locate the areas that look like text.

## Recognise

Turn visual patterns into characters.

## Use

Return words you can select and copy.

## The photo does not start as editable text

A camera records light and colour, not the letters a word processor stores. OCR is the bridge: optical character recognition converts text visible in an image into recognised characters.

Source: [Google ML Kit: Text recognition v2](https://developers.google.com/ml-kit/vision/text-recognition/v2)

## How does the system find text in a photo?

The system identifies likely text regions and their positions. A recogniser can organise the result into blocks, lines, words and individual symbols. The boxes in the carousel illustrate this step; they are not a recording of one phone’s internal process.

Source: [Google ML Kit: Text recognition v2](https://developers.google.com/ml-kit/vision/text-recognition/v2)

## How do pixels become letters and numbers?

Modern text recognisers use trained models to recognise character and word patterns in images. The result is text data, plus information such as where it appeared. Different tools can use different processing steps, languages and models. This simple sequence explains the idea, not one universal algorithm.

Source: [Google ML Kit: Text recognition v2](https://developers.google.com/ml-kit/vision/text-recognition/v2) · [Google ML Kit: Recognize text in images on Android](https://developers.google.com/ml-kit/vision/text-recognition/v2/android)

## Now you can select, copy or translate

A phone interface can place selection handles over recognised text and let you copy it into another app. Apple’s Live Text is one example. Translation, a website link or another action can happen after recognition; those are additional features, not the same task as reading the letters.

Source: [Apple: Interact with text in a photo or video on iPhone](https://support.apple.com/en-ie/guide/iphone/iph37fdd714b/ios)

## A clean photo gives the model a better chance

Blur, tiny letters, reflections and awkward angles can make recognition harder. Use enough light, keep the text in focus and photograph it clearly. Supported scripts and languages vary by tool, so not every recogniser reads every language.

Source: [Google ML Kit: Text recognition v2](https://developers.google.com/ml-kit/vision/text-recognition/v2) · [Google ML Kit: Recognize text in images on Android](https://developers.google.com/ml-kit/vision/text-recognition/v2/android)

## Does copying text mean it is correct?

OCR can confuse similar characters or miss a small detail. Check names, dates, totals and reference numbers against the original before using them. Text recognition does not establish whether the document’s claim is true. Processing also varies by app: some recognition runs on the device, while other services can send an image to a server. Check the app’s privacy information before scanning sensitive material.

Source: [Google ML Kit: Recognize text in images on Android](https://developers.google.com/ml-kit/vision/text-recognition/v2/android) · [Apple: Interact with text in a photo or video on iPhone](https://support.apple.com/en-ie/guide/iphone/iph37fdd714b/ios) · [Microsoft Learn: Call the Azure Vision Read API](https://learn.microsoft.com/en-us/azure/cognitive-services/Computer-vision/how-to/call-read-api)

## See the explanation in slides

These original diagrams explain the mechanism. The carousel is in English.

View all 10 English slides

Slide 1 / 10

Slide 2 / 10

Slide 3 / 10

Slide 4 / 10

Slide 5 / 10

Slide 6 / 10

Slide 7 / 10

Slide 8 / 10

Slide 9 / 10

Slide 10 / 10

[Download the English carousel PDF](https://a-samadi.com/assets/writing/how-photo-text-recognition-works/how-photo-text-recognition-works-carousel.pdf)

## Sources

Primary references checked on 10 October 2026. Product support and behavior can vary.

- [Google ML Kit: Text recognition v2](https://developers.google.com/ml-kit/vision/text-recognition/v2)

- [Google ML Kit: Recognize text in images on Android](https://developers.google.com/ml-kit/vision/text-recognition/v2/android)

- [Apple: Interact with text in a photo or video on iPhone](https://support.apple.com/en-ie/guide/iphone/iph37fdd714b/ios)

- [Apple Support: Copy and translate text from photos](https://support.apple.com/en-us/120004)

- [Apple Newsroom: iOS 15 is available today](https://www.apple.com/newsroom/2021/09/ios-15-is-available-today/)

- [Google: ML Kit guides](https://developers.google.com/ml-kit/guides)

- [Microsoft Learn: Call the Azure Vision Read API](https://learn.microsoft.com/en-us/azure/cognitive-services/Computer-vision/how-to/call-read-api)

[How to check an image claim, AI-made or not](https://a-samadi.com/writing/verify-ai-image-claims.html)
