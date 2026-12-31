# NestTidy (理巢)

[简体中文](README.md) | English

**An offline Windows folder organizer for downloads and local media libraries. See where every file will go before you decide to run anything.**

![Version](https://img.shields.io/badge/version-1.17.0-166451)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB)
[![Windows regression](https://github.com/NopantsNobra/NetTidy/actions/workflows/windows-regression.yml/badge.svg?branch=main)](https://github.com/NopantsNobra/NetTidy/actions/workflows/windows-regression.yml)
[![Browser smoke](https://github.com/NopantsNobra/NetTidy/actions/workflows/browser-smoke.yml/badge.svg?branch=main)](https://github.com/NopantsNobra/NetTidy/actions/workflows/browser-smoke.yml)

It began with a simple need: BT/PT downloads leave behind messy, deeply nested folders that are hard to browse. NestTidy reduces that nesting automatically. It is built for P2P players, BT/PT users, and digital hoarders.

NestTidy applies fixed structural rules to strip redundant shell folders and lift scattered files to the right place inside their resource pack. Name collisions are resolved from the source folder chain — never by overwriting or adding numeric suffixes. It does no semantic classification, uploads nothing, and needs no third-party runtime dependencies.

## Who it is for

- Your resource packs are buried in deep folders and you want to tidy them without blindly moving files;
- You need to keep a seeding directory — use copy mode first, verify the result, then consider in-place mode;
- You want traceability: review every path mapping before execution, and undo in-place runs from a transaction log.

## What it does

| Feature | Description |
| --- | --- |
| Preview | Read-only scan producing a frozen plan, with each file's destination, action and reason; switch between the path table and a before/after directory tree, with the filter chips applying to both |
| Outcome summary | Depth, directories containing files, file-count conservation, renames and zero overwrites — all derived from the frozen plan |
| Copy mode | Writes to a separate output directory, leaving the source untouched; ideal for first use and seeding |
| In-place mode | Moves, renames and cleans empty folders inside each pack; confirmed before execution (with seeding/media-library reminders) and undoable |
| Duplicate files | Two-stage detection with full-signature verification in group cards; four keep suggestions (shortest path / oldest / newest / prefer a folder), recycle bin by default with permanent deletion as an advanced action; cross-page selection summary and list |
| Attribute repair | Clears read-only, hidden and Zone.Identifier (mark-of-the-web) attributes on demand, with an explanation of the effects |
| Diagnostics and recovery | Rule hits, anomalies (with an inline summary and shortcut on the preview page), a recovery center (task history, undo pre-check, resume entry; one click from the header), plus CSV/JSON/Markdown reports |

The web UI offers four independent tabs, a recent-folders shortcut row, an execution-mode explainer with target disk free space, progress feedback and a narrow-screen layout. Rules, API contracts and execution boundaries are documented in the [product manual](docs/理巢_产品开发手册_v1.0.md) and the [rule reference](docs/规则对照表.md).

## Getting started

Requires Windows 10/11, Python 3.11+ and a modern browser. Double-click `start_nesttidy.bat`, or run `python -m nesttidy.app` from the repository directory, then open [http://127.0.0.1:8766](http://127.0.0.1:8766). The service listens only on localhost and needs no `pip install`.

For the first run, choose copy mode with an output directory that does not contain or sit inside the source. The EXE has not passed release acceptance yet; running from source is currently recommended.

## Current status

v1.17.0, rule version `P0-R0-R5-R6-v5`. Windows and Chromium CI pass on both supported Python versions; the maintainer has used it on real directories at the 200,000–300,000 file scale. Performance experiment methodology, unverified items and pending decisions are in the [roadmap](ROADMAP.md).

## Project links

- [Detailed introduction](docs/理巢_详细介绍.md) — design, architecture and trade-offs
- [Product manual](docs/理巢_产品开发手册_v1.0.md) — scope, workflow and explicit non-goals
- [Rule reference](docs/规则对照表.md) — the single authoritative definition of rule semantics
- [Roadmap](ROADMAP.md) — acceptance status, performance experiments and outstanding work
- [Changelog](CHANGELOG.md) · [Commit history](https://github.com/NopantsNobra/NetTidy/commits/main)

Maintained by 服雲 as a personal project and licensed under the [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE) (Copyright © 2025-2026 服雲). Author: [github.com/NopantsNobra](https://github.com/NopantsNobra); repository: [github.com/NopantsNobra/NetTidy](https://github.com/NopantsNobra/NetTidy).
