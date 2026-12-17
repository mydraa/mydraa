# Lucas Marge

I study **Networks & Telecommunications** at IUT de Blagnac in Toulouse, France, specializing in cybersecurity. I’m interested in **AI infrastructure**, especially how coding agents use tools, access files and communicate over a network.

I’m looking for a **2027 internship** in AI infrastructure, backend engineering or platform engineering.

## What I’m exploring

How much access does a coding agent need to finish a task?

My next experiment is to run the same coding tasks in isolated Linux environments with different file and network permissions. I want to measure task completion, blocked actions and execution time, then publish the test cases so others can reproduce the results.

## Selected projects

### [GitHub Metrics](./.github/scripts/generate_metrics.py) · Python, GraphQL, GitHub Actions

The dashboard below is generated from GitHub’s GraphQL API. The Python script aggregates daily activity, calculates streaks and renders two SVGs for light and dark mode. A [scheduled workflow](./.github/workflows/metrics.yml) keeps them up to date.

### [GeoMaster](https://github.com/mydraa/geo) · JavaScript

A bilingual geography atlas for GeoGuessr players. Combine clues like driving side, road markings and license plates to narrow down possible countries, then practice with a photo quiz.

### [IoT telemetry pipeline](https://github.com/mydraa/SAE23) · MQTT, Bash, SQL, PHP

A university project that follows sensor readings from an MQTT broker through a Bash ingestion script into a relational database and a live dashboard.

### [Radio routing on ESP32](https://github.com/mydraa/SAE32-part2) · ESP32, RF95

A six-stage networking lab covering multicast, packet forwarding, hop limits and duplicate suppression. The routing logic was tested in simulation. On-device radio validation is still pending.

## GitHub activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./github-metrics.svg">
  <source media="(prefers-color-scheme: light)" srcset="./github-metrics-light.svg">
  <img src="./github-metrics.svg" width="100%" alt="Lucas’s GitHub activity over the past year, including daily contributions, streaks and language usage">
</picture>
