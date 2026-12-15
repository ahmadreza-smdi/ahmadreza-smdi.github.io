---
canonical: "https://a-samadi.com/writing/how-building-digital-twins-work.html"
language: "en"
title: "How a building digital twin connects rooms to sensor data"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi"}
dates: [{"entity": "https://a-samadi.com/writing/how-building-digital-twins-work.html#article", "datePublished": "2026-10-11T00:08:56+03:30", "dateModified": "2026-12-15T02:39:58+03:30"}, {"entity": "https://a-samadi.com/writing/how-building-digital-twins-work.html", "dateModified": "2026-12-15T02:39:58+03:30"}]
---

Everyday ideas, explained

# How can a building have a live digital copy?

A building digital twin connects a model of rooms and equipment to data from the building. A temperature reading can show which room is warm and help a manager find the cooling equipment that serves it. Check the time of the last reading before drawing a conclusion. [[Source 1]](https://www.ibm.com/think/topics/digital-twin) [[Source 2]](https://learn.microsoft.com/en-us/azure/digital-twins/tutorial-end-to-end)

By [Ahmadreza Samadi](https://a-samadi.com/about.html) · 11 October 2026 · Updated 15 December 2026

## At a glance

A building digital twin connects a model of spaces and equipment to operational data. Use it to locate a condition and decide what to inspect, while checking when the readings were updated. A warm room does not prove a failed component, and a connected view does not guarantee savings.

Original pastel butter yellow carousel. Simplified diagrams, not product screenshots.

## Measure

Sensors collect readings from the building.

## Connect

Each reading belongs to a room or piece of equipment.

## Use

People inspect the updated model and decide what to check.

## How does the model identify rooms and equipment?

The model represents spaces and equipment, including how they connect. A sensor can belong to Room 3, which belongs to Floor 2. These relationships make a reading meaningful: it is not just a temperature, but a temperature in a particular place.

Source: [Microsoft Learn: Connect an end-to-end Azure Digital Twins solution](https://learn.microsoft.com/en-us/azure/digital-twins/tutorial-end-to-end)

## How do sensor readings reach the digital model?

Devices can measure temperature, energy use or other conditions. Software links incoming readings to the matching assets. A visual model can put that information beside the rooms and systems it describes. The readings and buildings in this carousel are fictional teaching examples.

Source: [Autodesk Tandem: Features](https://intandem.autodesk.com/features/) · [Microsoft Learn: Connect an end-to-end Azure Digital Twins solution](https://learn.microsoft.com/en-us/azure/digital-twins/tutorial-end-to-end)

## When did the room temperature last update?

As new data arrives, the model can update. How often that happens depends on the sensors, connections and software. The illustrated change from 24°C at 09:00 to 28°C at 09:05 is not a real measurement or a promised update speed.

Source: [Autodesk Tandem: Features](https://intandem.autodesk.com/features/) · [Microsoft Learn: Connect an end-to-end Azure Digital Twins solution](https://learn.microsoft.com/en-us/azure/digital-twins/tutorial-end-to-end)

## How can a warm room guide a maintenance check?

If one room becomes unusually warm, the model helps a manager locate it and examine the cooling equipment serving it. The reading does not prove which part has failed. The benefit is context for the person making the decision.

Source: [Autodesk Tandem: Features](https://intandem.autodesk.com/features/)

## How is a digital twin different from a static 3D model?

A standalone static 3D model shows shape and layout. A building digital twin connects a representation to operational data. Some implementations also support simulations: for example, estimating what a different cooling schedule might do before changing the physical building. An estimate depends on the model and its assumptions.

Source: [IBM: What is a digital twin?](https://www.ibm.com/think/topics/digital-twin)

## What should you check when a sensor stops updating?

If a sensor stops sending data, its last value may remain on screen. An old number can look precise without describing the room now. Check the update time and data quality. The twin is a useful connected view, not an exact copy that knows everything or guarantees savings.

Source: [Autodesk Tandem: Features](https://intandem.autodesk.com/features/) · [Microsoft Learn: Connect an end-to-end Azure Digital Twins solution](https://learn.microsoft.com/en-us/azure/digital-twins/tutorial-end-to-end)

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

[Download the English carousel PDF](https://a-samadi.com/assets/writing/how-building-digital-twins-work/how-building-digital-twins-work-carousel.pdf)

## Sources

Primary references checked on 10 October 2026. Product support and behavior can vary.

- [IBM: What is a digital twin?](https://www.ibm.com/think/topics/digital-twin)

- [Autodesk Tandem: Features](https://intandem.autodesk.com/features/)

- [Microsoft Learn: Connect an end-to-end Azure Digital Twins solution](https://learn.microsoft.com/en-us/azure/digital-twins/tutorial-end-to-end)

[A beautiful building model can still be out of date](https://a-samadi.com/writing/building-digital-twin-data-freshness.html)
