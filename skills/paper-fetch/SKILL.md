---
name: paper-fetch
description: Fetch academic paper PDFs and embedded native figures from 226+ scholarly sources and DOI/publisher URLs using @psychoscales/vowbook-paper-fetch (paper-fetch). Use when downloading papers from links, checking supported academic sources, handling paywall/verification browser sessions, or batch-fetching local PDF and figure files.
license: MIT
---

# paper-fetch

Acquire academic paper PDFs and embedded native figure images from scholarly URLs or DOIs via `@psychoscales/vowbook-paper-fetch` (`paper-fetch`).

## Scope & Companion Skills

- **Scope**: Covers acquiring paper PDFs and embedded figures from URLs (`URL/DOI -> local PDF + native figures`), checking supported sources, and handling browser login/verification sessions.
- **Companion workflows**: For multi-paper parallel subagent orchestration, PDF readability verification, or figure/formula/table fidelity when analyzing fetched papers, pair with the `swiftscholar` skill.
- **Language**: Respond in the user's language.

## Install & Invocation

Always check whether `paper-fetch` is already available before choosing how to invoke it:

```bash
command -v paper-fetch
```

- **If installed**: Run `paper-fetch ...` directly.
- **If not installed**: Either install globally (requires Node.js >= 18; `optionalDependencies` install the native binary for macOS/Linux/Windows `arm64` & `x64`):
  ```bash
  npm i -g @psychoscales/vowbook-paper-fetch
  ```
  Or invoke on demand with `npx`:
  ```bash
  npx --yes @psychoscales/vowbook-paper-fetch ...
  ```

## Commands & Options

`paper-fetch` uses standard Go single-dash flags (`-work-dir`, `-force`, `-browser`, `-h`). Pass all flags **before** positional `URL` arguments.

### Fetch One or More Papers

```bash
paper-fetch [options] URL [URL ...]
```

Multiple URLs can be passed in a single invocation; each paper is isolated in its own directory under `<work-dir>/paper-<hash>/`.

### List Supported Sources

```bash
paper-fetch sources
```

Prints the live list of **226 registered academic sources** plus **11 platform-family / DOI entry hosts** (`biorxiv.org`, `medrxiv.org`, `pnas.org`, `epubs.siam.org`, `worldscientific.com`, `science.org`, `sciencemag.org`, `pubs.acs.org`, `academic.oup.com`, `doi.org`, `dx.doi.org`). Always run `paper-fetch sources` instead of guessing whether a domain is supported.

### Options

| Option | Default | Behavior |
| --- | --- | --- |
| `-work-dir <dir>` | `~/Documents/vowbook` | Output root directory. Each URL maps to `<work-dir>/paper-<hash>/` containing `paper.pdf` and `figures/<pdf-hash>/figure-*.png`. |
| `-force` | `false` | Force re-fetching PDF and figures, replacing existing files. **Only pass `-force` when the user explicitly asks for a fresh download.** By default, `paper-fetch` reuses succeeded files (`reused`) and only retries prior failures. |
| `-browser <path>` | auto-detect | Path to a local Chromium or Google Chrome binary (never downloads a browser). Static pages and direct PDFs work without a browser; dynamic pages, verification challenges, and logins require a local Chromium/Chrome. |
| `-h`, `--help` | — | Print full CLI usage. |

### Environment Variables

| Variable | Purpose |
| --- | --- |
| `VOWBOOK_STATE_DIR` | Override the local state directory used for saved sessions and local cache. |
| `VOWBOOK_INTERACTIVE` | Set `0` to force non-interactive mode (no interactive browser/UI prompts) or `1` for interactive runs. |

## Output Contract & Exit Codes

Stdout is always a **JSON array** whose elements appear in the exact order of the input `URL` arguments.

| Exit Code | Meaning | Required Agent Check |
| --- | --- | --- |
| `0` | All requested PDFs were delivered (`success`) or reused (`reused`). | **Do not assume figures succeeded on exit `0`.** Parse stdout JSON and inspect each item's `status` and `figures[]` — an item can have `status: "partial"` when PDF succeeded but some figures failed. |
| `1` | At least one requested PDF failed. | Parse stdout JSON, report per-URL statuses, deliver any papers whose PDFs succeeded, and surface `failure.type` + `failure.reason` for failed items. |
| `2` | Invalid arguments, work-dir configuration error, or output write error. | Read stderr, fix flags or directory permissions, and retry. |

- **Item `status` values**: `success`, `reused`, `partial` (PDF `success` or `reused`, at least one figure `failed`), `failed`.
- **Failure `type` values**: `invalid_link`, `source_unsupported`, `file_unavailable`.

For the full JSON schema, concrete examples (`success`, `partial`, `failed`), matching layers, and troubleshooting table, read [`references/output-contract.md`](references/output-contract.md).

## Interactive Auth, Verification & Failure Handling

1. **Public PDFs**: Downloaded directly without opening a browser window.
2. **Verification challenges & login walls**: When a site presents human verification (e.g., PMC) or an institutional/subscription login wall, `paper-fetch` opens a visible local Chromium/Chrome window so the user can complete the challenge or sign in. The session is saved locally and reused on future calls.
   - **Guardrail**: Never attempt to solve CAPTCHAs, bypass paywalls, or scrape around access controls. Tell the user to complete login or verification in the visible browser window, then re-run the same `paper-fetch` command (already-fetched files are reused automatically).
   - **Privacy**: Never read, inspect, or print local session or state credential files.
3. **Partial deliveries (`status: "partial"`)**: Deliver `pdf.path` and every figure whose `status` is `success` or `reused`, and explicitly explain why failed figures could not be extracted (for example, full-page scanned figures that cannot be separated as embedded objects).
4. **Failed deliveries (`status: "failed"`)**: Always preserve and return the input `link`, `failure.type`, and `failure.reason`. Never drop a failed link silently or fabricate local files.
5. **Retries**: Re-run `paper-fetch` with the same `-work-dir` and URL(s) after fixing the issue or completing login — do not pass `-force` unless full replacement is requested.
