---
name: swiftscholar
description: Orchestrate academic paper research workflows with the SwiftScholar (文枢学术) CLI suite. Fetches single or batch paper URLs/DOIs via @psychoscales/vowbook-paper-fetch, coordinates parallel subagents for multi-paper tasks, and enforces PDF readability, native figure, formula, and table fidelity without imposing a fixed reading template.
license: MIT
---

# SwiftScholar (文枢学术)

Orchestrate academic paper research workflows using the SwiftScholar CLI suite (`@psychoscales/vowbook-paper-fetch`).

## Role & Boundaries

- **Purpose**: Turn paper URLs, DOIs, or local PDFs into verified, figure-grounded research deliverables — summaries, Q&A with page citations, translations, cross-paper comparison matrices, slide outlines, evidence or BibTeX extraction, or custom reports.
- **Unopinionated output structure**: Do not impose a fixed reading template, chapter skeleton, or length budget. Follow the user's requested format, depth, tone, and language. If the user pairs SwiftScholar with a dedicated reading or note-taking skill (or provides their own template), let that skill govern output structure while SwiftScholar handles acquisition, batch orchestration, and material fidelity.
- **Language**: Respond in the user's language unless they specify otherwise.

## 1. Acquire & Verify Materials

### Paper URLs & DOIs (`@psychoscales/vowbook-paper-fetch`)

When the user supplies one or more paper links or DOIs, fetch local PDFs and native embedded figures first using `paper-fetch`:

1. **Check CLI availability**:
   ```bash
   command -v paper-fetch
   ```
   Use `paper-fetch ...` if installed, or `npx --yes @psychoscales/vowbook-paper-fetch ...` otherwise (requires Node.js >= 18).
2. **Fetch in batch** (pass Go single-dash flags before positional URLs):
   ```bash
   paper-fetch [-work-dir <dir>] [-force] [-browser <path>] URL [URL ...]
   ```
   - Default `-work-dir` is `~/Documents/vowbook`; each URL is isolated under `<work-dir>/paper-<hash>/`.
   - Omit `-force` by default so already-fetched files report `reused` and only prior failures retry; only pass `-force` when the user explicitly requests a fresh download.
   - To check whether a site is supported before or after a failure, run `paper-fetch sources` rather than guessing (226 registered sources plus 11 platform-family / DOI hosts).
   - Optional environment variables: `VOWBOOK_STATE_DIR` (override session/cache state directory), `VOWBOOK_INTERACTIVE` (`0` for non-interactive runs, `1` for interactive runs).
3. **Inspect JSON stdout and exit codes**:
   - Stdout is a JSON array matching the input URL order, with `link`, `directory`, `source`, `status` (`success` | `reused` | `partial` | `failed`), `pdf` (`path`, `status`, `failure`), and `figures[]` (`name`, `path`, `page`, `object`, `status`, `failure`).
   - Exit codes: `0` (all PDFs delivered or reused), `1` (at least one PDF failed), `2` (invalid arguments, work-dir error, or write error).
   - **Important**: Exit `0` can still contain items with `status: "partial"` (PDF delivered, >= 1 figure failed). Always parse stdout JSON and check both `status` and `figures[]`.
4. **Auth, verification & privacy guardrails**:
   - Public PDFs download directly. For human verification (e.g., PMC) or subscription/institution login walls, `paper-fetch` opens a visible Chromium/Chrome window so the user can sign in or complete the challenge; the session is saved locally for reuse.
   - Never bypass paywalls, scrape around access restrictions, or solve CAPTCHAs. Ask the user to complete login/verification in the opened browser window, then re-run `paper-fetch` without `-force`.
   - Never read or print local session or credential state files.
   - Report `partial` and `failed` URLs honestly with `failure.type` (`invalid_link`, `source_unsupported`, `file_unavailable`) and `failure.reason`.

### Local PDFs & Readability Pre-Check

- **Local PDFs**: Read user-supplied local PDFs directly without invoking `paper-fetch`.
- **Readability pre-check**: Before summarizing, translating, or quoting from any PDF, verify whether body text, equations, tables, and figure captions extract cleanly. Explicitly mark scanned, garbled, or unreadable pages or regions — never guess or reconstruct missing text from prior knowledge.

## 2. Multi-Paper Parallel Orchestration (Batch Workflow)

When the user provides multiple papers (a list of URLs, a folder of PDFs, or a reading batch), dispatch parallel subagents per paper instead of analyzing everything sequentially inside a single context:

1. **Before dispatch**:
   - Fetch all remote URLs in a single `paper-fetch` call so each paper lands in its own `<work-dir>/paper-<hash>/` directory.
   - Assign each paper a unique, non-overlapping output path if files are being written.
   - Run the PDF readability check upfront (note unreadable pages/regions and any `partial` figure extractions) so subagents do not guess over corrupted text.
2. **Dispatch**:
   - Assign **one subagent per independent paper**; keep **dependent papers** (companion papers, follow-up studies, or shared-dataset series needing direct cross-reference) in the same subagent.
   - **Subagents do not inherit this skill.** Include explicitly in every subagent prompt: PDF file path, extracted figure manifest (`path` + `page`), unreadable-page notes, the user's exact task/format/language, target output path (if writing files), and the core **Academic Fidelity Guardrails** from Section 3.
   - Have each subagent write its per-paper output to its assigned path (when applicable) and return only a **compact completion summary** (output path, status, key takeaways, and caveats/unreadable items) rather than pasting full prose back into the parent context.
3. **After dispatch**:
   - Review each subagent output against the user's request and Section 3 guardrails; send back any non-compliant deliverable for revision before accepting it.
   - Perform all writes to shared targets (cross-paper synthesis matrices, index pages, shared `.bib` files, shared folders, or reference managers) **centrally in the parent agent** to prevent concurrent write conflicts.

## 3. Academic Fidelity Guardrails (Task-Agnostic)

Apply these evidence and formatting rules to any output produced from papers:

- **Factual & source grounding**:
  - Only attribute to a paper what the paper itself supports. Clearly separate **author claims** from **empirical evidence** and from **supplemented external context** (always label external context with its explicit source).
  - When a detail is missing from the paper, state that it is not provided in the source rather than filling the gap from memory.
  - Never fabricate DOIs, venues, publication status, author affiliations, metrics, or citations; mark unverifiable bibliographic metadata as unverified.
- **Figures & captions**:
  - Only embed or cite real local image paths delivered by `paper-fetch` (or provided by the user).
  - Ground figure explanations in the PDF's page number and original caption. Treat visual/VLM inspection as an assistive aid only — never present visual inference as a stated paper claim or contradict the caption.
  - Introduce embedded figures in the surrounding text; for unextracted (`partial`) or captionless/unreadable figures, state the limitation explicitly.
- **Formulas**:
  - Whenever quoting equations from a paper, preserve original symbols, subscripts/superscripts, coefficients, and normalization verbatim — never silently rewrite or "simplify" formulas.
  - Use `$...$` for inline math and standalone `$$...$$` blocks for display math, wrap multi-character subscripts/superscripts in braces (`$\pi_{old}$`, `$x^{max}$`), and never wrap mathematical symbols in code backticks.
  - Mark illegible symbols explicitly as unreadable.
- **Tables**:
  - When transcribing tables, preserve original column headers, units, signs, and numeric precision without rounding, zero-padding, or silent omission.
  - Use Markdown tables only for flat grids with no merged cells. For any table containing `rowspan` or `colspan`, use HTML `<table>` rather than empty Markdown columns (`| |`). Read [`references/table-html.md`](references/table-html.md) before transcribing multi-level or merged-cell tables.

## 4. Pre-Delivery Check

Before returning the final response, verify:

1. **Delivery completeness**: Every requested URL or PDF is accounted for; `partial` extractions and `failed` links are reported honestly with reasons.
2. **Source grounding**: Claims trace back to the PDFs, missing items are flagged rather than guessed, and external additions are explicitly labeled.
3. **Figures**: All referenced image paths exist locally and explanations align with the PDF page and original caption.
4. **Formulas**: Any quoted equations match the original notation verbatim with valid LaTeX syntax and no backtick-wrapped math.
5. **Tables**: Transcribed numbers preserve original precision, and any table with merged cells uses valid HTML `<table>`.
