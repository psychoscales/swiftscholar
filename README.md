English | [简体中文](./README.zh-CN.md)

# SwiftScholar (文枢学术) Agent Skills

Official Agent Skills suite for **SwiftScholar (文枢学术)** academic research CLIs by Psychoscales.

Designed for AI coding and research agents (Claude Code, Codex, Cursor, OpenClaw, and other [Agent Skills](https://agentskills.io) compatible hosts), this skill helps agents turn paper-related user goals into organized workflows around SwiftScholar's paper-material capabilities. CLI implementation details are maintained by the CLI project, not duplicated here.

## Installation

### Install Skills (`skills.sh`)

Install all skills in the SwiftScholar suite:

```bash
npx skills add psychoscales/swiftscholar
```

Or install the scenario-orchestration skill explicitly:

```bash
npx skills add psychoscales/swiftscholar --skill swiftscholar
```

### CLI Capability

When a user scenario requires remote paper material, the skill invokes the SwiftScholar paper-material CLI. The CLI project owns its installation, arguments, sources, output, and runtime behavior; use the currently installed capability as the source of truth.

## Available Skill

| Skill | Capability | Purpose | When to Use |
| --- | --- | --- | --- |
| [`swiftscholar`](./skills/swiftscholar/SKILL.md) | SwiftScholar paper-material CLI | User-scenario orchestration: identify the paper task, prepare one or more papers, organize handoffs, and continue with the requested downstream workflow | Collecting papers, preparing a literature set, or preparing paper material for a later research task |

## Quick Start Examples

After installing the skill, describe the user's goal in natural language:

- **Prepare one paper:**
  > Prepare this paper so I can read it later.
- **Prepare a literature set:**
  > Collect these five papers as a research set and tell me which materials were unavailable.
- **Prepare and continue:**
  > Prepare these three papers, then hand them to the next task for a comparison of their methods and experiments.
- **Use local material:**
  > I already have the PDF locally. Continue this research task from that material.
- **Resume after access is granted:**
  > This paper needs sign-in to prepare. Continue the original task after I finish verification.

## Repository Structure & Roadmap

```text
swiftscholar/
├── LICENSE
├── README.md
├── README.zh-CN.md
└── skills/
    └── swiftscholar/
        └── SKILL.md
```

The published skill focuses on user-scenario orchestration around SwiftScholar's paper-material CLI. It does not include paper-reading, translation, review, or note-taking guidance. Future research-task skills can be added independently.

## License

The Agent Skills and documentation in this repository are licensed under the [MIT License](./LICENSE).

The underlying `@psychoscales/vowbook-paper-fetch` binary packages are distributed under their own package license on npm.
