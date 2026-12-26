[![Lucas — Networks & AI systems. A radio packet travels from a source through a relay to a receiver.](./assets/radio-link.svg)](https://github.com/mydraa/SAE32-part2)

**Looking for a 2027 internship in AI infrastructure or software engineering** · [Connect on LinkedIn ↗](https://www.linkedin.com/in/lucas-marge-57b9053b7/)

I study Networks & Telecommunications at IUT de Blagnac, University of Toulouse. I like working with small devices because every design choice has a cost. How much history should a radio keep? How much processing can a camera do locally?

Right now I’m exploring how to isolate AI agents on Linux and limit what they can access.

## How do you stop a radio from forwarding the same packet twice?

In my [ESP32 radio lab](https://github.com/mydraa/SAE32-part2), a relay can hear a packet again after several others have passed through. Remembering only the last packet misses those delayed copies.

The relay stores the **last 10 successful forwards** in a circular buffer. It checks each incoming packet against the sender ID and sequence number. If both match a stored entry, the relay drops the duplicate. A failed transmission leaves the buffer unchanged.

[Read the relay logic (FR) →](https://github.com/mydraa/SAE32-part2/blob/main/docs/etape-6.md) · [Browse all six stages](https://github.com/mydraa/SAE32-part2#les-six-étapes)

## More projects

**[Object detection on Raspberry Pi](https://github.com/mydraa/yolo)**  
Picamera2 captures frames, YOLO detects objects on the Pi, and a Discord webhook sends an alert when a target appears.

**[IoT monitoring dashboard](https://github.com/mydraa/SAE23)**  
A Bash script subscribes to MQTT topics and writes sensor readings to MySQL. A PHP dashboard shows current values alongside historical averages.

**[GeoMaster](https://github.com/mydraa/geo)**  
An interactive atlas in English and French. Filter countries by clues you can see from the road, like license plates, driving side and roadside posts.

## GitHub activity

I built [this dashboard in Python](https://github.com/mydraa/mydraa/blob/main/.github/scripts/generate_metrics.py) using GitHub’s GraphQL API and GitHub Actions.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./github-metrics.svg">
  <source media="(prefers-color-scheme: light)" srcset="./github-metrics-light.svg">
  <img src="./github-metrics.svg" width="100%" alt="Lucas’s GitHub activity over the past year, including daily contributions, streaks and language usage">
</picture>
