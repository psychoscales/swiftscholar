English | [简体中文](./README.zh-CN.md)

# SwiftScholar (文枢学术) Agent Skills

Official Agent Skills suite for **SwiftScholar (文枢学术)** academic research CLIs by Psychoscales.

Designed for AI coding and research agents (Claude Code, Codex, Cursor, OpenClaw, and other [Agent Skills](https://agentskills.io) compatible hosts), these skills teach agents how to reliably invoke SwiftScholar CLI tools, parse structured outputs, handle interactive verification or login walls cleanly, and maintain strict fidelity to primary paper evidence.

## Installation

### Install Skills (`skills.sh`)

Install all skills in the SwiftScholar suite:

```bash
npx skills add psychoscales/swiftscholar
```

Or install a single skill:

```bash
npx skills add psychoscales/swiftscholar --skill swiftscholar
npx skills add psychoscales/swiftscholar --skill paper-fetch
```

### Underlying CLI (Optional Pre-install)

The skills invoke [`@psychoscales/vowbook-paper-fetch`](https://www.npmjs.com/package/@psychoscales/vowbook-paper-fetch) via `paper-fetch` if already installed, or fall back to `npx --yes @psychoscales/vowbook-paper-fetch`. To install it globally (requires Node.js >= 18):

```bash
npm i -g @psychoscales/vowbook-paper-fetch
paper-fetch --help
```

Platform binaries are installed automatically via `optionalDependencies` for macOS (`arm64`, `x64`), Linux (`arm64`, `x64`), and Windows (`arm64`, `x64`).

## Available Skills

| Skill | CLI Dependency | Purpose | When to Use |
| --- | --- | --- | --- |
| [`swiftscholar`](./skills/swiftscholar/SKILL.md) | `@psychoscales/vowbook-paper-fetch` | End-to-end academic research workflow orchestrator (fetching, multi-paper parallel subagents, readability checks, figure/formula/table fidelity) | Reading, translating, summarizing, comparing multiple papers, or pairing paper acquisition with your own reading/note templates |
| [`paper-fetch`](./skills/paper-fetch/SKILL.md) | `@psychoscales/vowbook-paper-fetch` | Atomic CLI skill for fetching paper PDFs and embedded native figures across 226+ registered sources and DOI/publisher hosts | Downloading papers from URLs/DOIs, checking supported academic sites (`paper-fetch sources`), handling browser verification/login sessions, or inspecting JSON output |

## Quick Start Examples

After installing the skills, send natural-language prompts directly to your agent:

- **Fetch a single arXiv or publisher URL:**
  > Fetch the PDF and embedded figures for `https://arxiv.org/abs/1706.03762` into `~/Documents/papers`, and verify whether all figures extracted cleanly.
- **Batch-fetch and compare multiple papers:**
  > Download these three papers (`https://arxiv.org/abs/1512.03385`, `https://arxiv.org/abs/1706.03762`, `https://doi.org/...`), read them in parallel, and produce a side-by-side comparison table of their architectures and key results with exact numbers.
- **Handle paywall or verification login sessions:**
  > Fetch this IEEE Xplore / ScienceDirect / PMC paper link. If it requires verification or institutional login, pause for me to sign in via the browser window and then reuse the saved files.
- **Pair with custom templates or external tools:**
  > Fetch these papers using `paper-fetch`, verify every cited table and equation against the PDFs, and format the notes for my LaTeX draft / Zotero library / custom reading template.

## Repository Structure & Roadmap

```text
swiftscholar/
├── LICENSE
├── README.md
├── README.zh-CN.md
└── skills/
    ├── paper-fetch/
    │   ├── SKILL.md
    │   └── references/
    │       └── output-contract.md
    └── swiftscholar/
        ├── SKILL.md
        └── references/
            └── table-html.md
```

This repository uses the multi-skill `skills/` monorepo layout so new skills can be added alongside `paper-fetch` and `swiftscholar` as additional SwiftScholar CLI packages are released.

## License

The Agent Skills and documentation in this repository are licensed under the [MIT License](./LICENSE).

The underlying `@psychoscales/vowbook-paper-fetch` binary packages are distributed under their own package license on npm.
