English | [简体中文](./README.zh-CN.md)

# SwiftScholar (文枢学术) Agent Skills

Official Agent Skills suite for **[SwiftScholar (文枢学术)](https://www.psychoscales.com/en/swiftscholar)** academic research workflows by [Psychoscales](https://www.psychoscales.com/en) ([Vowbook Kit](https://www.psychoscales.com/en/vowbook)).

Built for Claude Code, Codex, Cursor, OpenClaw, and other [Agent Skills](https://agentskills.io) compatible hosts, this suite turns high-frequency academic research workflows into **scenario-focused, progressive-disclosure skills** powered by SwiftScholar CLIs for both single-paper work and parallel subagent batches.

## Design Principles

1. **Progressive Disclosure (L1 / L2 / L3)**:
   - **L1 (Frontmatter)**: Concise triggers + explicit sibling boundaries to prevent skill routing collisions.
   - **L2 (`SKILL.md`, ≤ 150 lines)**: Decision tree, required CLIs/install pointers, core workflow, and single-writer guardrails only.
   - **L3 (`prompts/`, `templates/`, `references/`)**: Subagent prompt templates, output skeletons, fidelity guardrails, and checklists loaded only on the active branch (or directly read by isolated subagents).
2. **Explicit CLI Showcase + Runtime `--help` Discovery**:
   - Each skill clearly declares which companion CLIs it pairs with, what each CLI does, and how to install it, while keeping **zero CLI flags, subcommands, JSON schemas, or Zotero backend internals hardcoded** inside `skills/`. Agents inspect the installed CLI's built-in `--help` at runtime.
3. **Self-Contained Skills**:
   - Shared references (`_shared/references/`) are synced into every skill that uses them so installing a single skill via `--skill <name>` never leaves broken links.

## Installation (`skills.sh`)

Install the full SwiftScholar skills suite:

```bash
npx skills add psychoscales/swiftscholar
```

Or install individual scenario skills:

```bash
npx skills add psychoscales/swiftscholar --skill swiftscholar
npx skills add psychoscales/swiftscholar --skill swiftscholar-read
npx skills add psychoscales/swiftscholar --skill swiftscholar-zotero
npx skills add psychoscales/swiftscholar --skill swiftscholar-compare
npx skills add psychoscales/swiftscholar --skill swiftscholar-digest
npx skills add psychoscales/swiftscholar --skill swiftscholar-migrate
npx skills add psychoscales/swiftscholar --skill swiftscholar-exam
```

## Companion CLIs & Quick Install

Install the SwiftScholar CLIs from npm (`optionalDependencies` automatically pull the matching binary for macOS, Linux, and Windows on `arm64` & `x64`):

```bash
npm install -g @psychoscales/vowbook-paper-fetch
npm install -g @psychoscales/vowbook-rss
npm install -g @psychoscales/vowbook-practice
# If a regional mirror (e.g. npmmirror) returns 404, install from the official registry:
# npm install -g @psychoscales/vowbook-paper-fetch --registry=https://registry.npmjs.org
# Verify installation and inspect available commands/options:
vowbook-paper-fetch --help
```

Or try a one-shot run via `npx` with `@latest` so caches do not stay pinned to an older release: `npx --yes @psychoscales/vowbook-paper-fetch@latest --help` (add `--registry=https://registry.npmjs.org` if your mirror hasn't synced yet).

Installed CLIs check npm once per day for newer releases and emit a `VOWBOOK_INTERACTION` `update_available` notice on `stderr` rather than silently auto-upgrading mid-run.

### SwiftScholar CLI Family

| CLI | Purpose | Distribution / Install | Product & Docs |
| --- | --- | --- | --- |
| **`vowbook-paper-fetch`**<br>*(Paper Fetch / 论文获取)* | Downloads local PDFs and native embedded figures from **226+ academic sources** (arXiv, Nature, IEEE Xplore, ScienceDirect, PubMed, ACM DL, Springer, CNKI, etc.) via URL/DOI, with reusable browser login sessions for gated papers | `npm install -g @psychoscales/vowbook-paper-fetch` | [Product](https://www.psychoscales.com/en/vowbook/paper-fetch) · [npm](https://www.npmjs.com/package/@psychoscales/vowbook-paper-fetch) |
| **`vowbook-rss`**<br>*(Paper Feed / 论文订阅)* | Subscribes to journals and preprint feeds (arXiv, Nature, etc.) and pulls only newly published unread entries for agent screening | `npm install -g @psychoscales/vowbook-rss` | [Product](https://www.psychoscales.com/en/vowbook/rss) · [npm](https://www.npmjs.com/package/@psychoscales/vowbook-rss) |
| **`vowbook-practice`**<br>*(Practice / 练习)* | Turns lecture notes or reading takeaways into interactive browser multiple-choice quizzes with local answer history *(optional companion CLI for `swiftscholar-exam`, not required by the 6 literature skills)* | `npm install -g @psychoscales/vowbook-practice` | [Product](https://www.psychoscales.com/en/vowbook/practice) · [npm](https://www.npmjs.com/package/@psychoscales/vowbook-practice) |

Explore the full catalog at [SwiftScholar](https://www.psychoscales.com/en/swiftscholar) and [Vowbook Kit](https://www.psychoscales.com/en/vowbook).

> **External Companion (Zotero)**: `swiftscholar-zotero`, `swiftscholar-compare`, and `swiftscholar-migrate` work alongside any user-installed **Zotero CLI or MCP server** (discovered via `--help` or tool schema at runtime). Zotero is a trademark of its owner and is not affiliated with Psychoscales.

## Available Skills

| Skill | Scenario Focus | Companion CLIs | Key Capabilities & Templates |
| --- | --- | --- | --- |
| [`swiftscholar`](./skills/swiftscholar/SKILL.md) | Hub orchestrator & batch prep | `vowbook-paper-fetch` *(for remote URLs/DOIs)*, optional `vowbook-rss` | Intent routing, single/batch material prep, auth-wall resume, subagent batch orchestration & compact handoff contract |
| [`swiftscholar-read`](./skills/swiftscholar-read/SKILL.md) | Single/batch reading & local archive | `vowbook-paper-fetch` *(optional for local PDFs; required for URLs/DOIs)* | 7-chapter deep read, 1-page quick brief, on-demand section/bilingual/formula verification, topic-folder Markdown archive, parallel subagent prompt |
| [`swiftscholar-zotero`](./skills/swiftscholar-zotero/SKILL.md) | Bidirectional Zotero workflow | `vowbook-paper-fetch` *(for URLs/DOIs/backfill)* + user's Zotero CLI/MCP | New papers → Zotero collection + child note; existing Zotero collection backfill; narrow-pane HTML template; parent-only serial Zotero writes |
| [`swiftscholar-compare`](./skills/swiftscholar-compare/SKILL.md) | Multi-paper comparison & group meetings | `vowbook-paper-fetch` *(for URLs/DOIs)*, optional Zotero CLI/MCP | 2-stage per-paper parallel extraction → parent synthesis (`compare-matrix`, Related Work, `group-meeting` brief) with apples-to-apples caveats |
| [`swiftscholar-digest`](./skills/swiftscholar-digest/SKILL.md) | Topic tracking & Paper Daily | `vowbook-rss` *(recommended feed)* + `vowbook-paper-fetch` *(Top-K only)* | Filter-before-fetch 2-stage pipeline: rank metadata/abstracts first, fetch & read only Top K picks into a daily/weekly digest |
| [`swiftscholar-migrate`](./skills/swiftscholar-migrate/SKILL.md) | Web export → CLI + Skill transition | Core needs none; optional `vowbook-paper-fetch`, `vowbook-rss`, Zotero CLI/MCP | Fast inventory of `aipaper-export-*.zip`, zero-re-read migration to local topic library and/or Zotero, and activation of recovery/compare/digest workflows |
| [`swiftscholar-exam`](./skills/swiftscholar-exam/SKILL.md) | Three-round exam prep & test authoring | Optional `vowbook-practice`, `vowbook-paper-fetch`, `typst` | Stage 0 audit + Round 1 (linear sweep) / Round 2 (thematic linking) / Round 3 (question-type sprint), anti-strawman MCQs, formal mocks, Typst/PDF binders & 3-gate QA |

## Quick Start Examples

- **Collect & prepare materials (`swiftscholar`)**:
  > Collect these 5 papers, keep their sources tracked, and tell me if any item needs login verification.
- **Deep read into local topic folder (`swiftscholar-read`)**:
  > Deep-read these 4 papers in parallel into my `VLA/` topic folder, or just verify Equation (3) and Table 2 from Section 3.2 in bilingual mode.
- **Bidirectional Zotero deep-read (`swiftscholar-zotero`)**:
  > Import these 6 links/PDFs into my Zotero `Cold-Start` collection with deep-read child notes — or scan `Cold-Start` and backfill notes for any item missing one.
- **Cross-paper comparison & group meeting (`swiftscholar-compare`)**:
  > Compare all 5 papers in my `world-models/` folder and generate a method/experiment matrix and a group-meeting briefing.
- **Paper Daily filter-then-read (`swiftscholar-digest`)**:
  > Screen today's candidate papers on LLM reasoning, pick the Top 3, and only fetch/read those into today's Paper Daily.
- **Migrate Web export (`swiftscholar-migrate`)**:
  > Inventory my unpacked `aipaper-export` directory and migrate it cleanly into my local topic library and Zotero without re-running existing analyses.
- **Course exam prep & mock papers (`swiftscholar-exam`)**:
  > Build a Round 1 (linear sweep with inline checks) → Round 2 (thematic cross-links) → Round 3 (question-type sprint) exam prep kit from these course slides and past quizzes, with anti-strawman MCQs and closed-book mock papers.

## Repository Structure

```text
swiftscholar/
├── LICENSE
├── README.md
├── README.zh-CN.md
├── _shared/
│   └── references/              # Canonical shared fidelity, table, terminology & checklist rules
├── scripts/
│   └── sync-and-validate.py     # Sync _shared/references and validate suite invariants
└── skills/
    ├── swiftscholar/            # Hub orchestrator + batch/subagent handoff contracts
    ├── swiftscholar-read/       # Deep read, quick brief, on-demand verify + subagent prompt
    ├── swiftscholar-zotero/     # Bidirectional Zotero flow + HTML template + serial write rules
    ├── swiftscholar-compare/    # 2-stage extract → compare matrix / group-meeting synthesis
    ├── swiftscholar-digest/     # 2-stage abstract screening → selective Top-K digest
    ├── swiftscholar-migrate/    # Web export archive inventory & lossless local/Zotero migration
    └── swiftscholar-exam/       # 3-round course exam prep, anti-strawman MCQs & 3-gate QA
```

Maintenance check:

```bash
python3 scripts/sync-and-validate.py --sync
```

## License

The Agent Skills and documentation in this repository are licensed under the [MIT License](./LICENSE).

Any underlying CLI binaries (such as `@psychoscales/vowbook-paper-fetch`, `@psychoscales/vowbook-rss`, and `@psychoscales/vowbook-practice`) are maintained and licensed separately by [SwiftScholar / Psychoscales](https://www.psychoscales.com/en/swiftscholar).
