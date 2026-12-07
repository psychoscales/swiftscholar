# `paper-fetch` Output Contract & Troubleshooting

Reference for parsing JSON output, exit codes, source matching layers, and handling failures from `@psychoscales/vowbook-paper-fetch` (`paper-fetch`).

## JSON Schema

`paper-fetch [options] URL [URL ...]` writes a JSON array to `stdout` in the exact order of the `URL` arguments.

| Field | Type | Description |
| --- | --- | --- |
| `link` | `string` | Input URL exactly as submitted. |
| `directory` | `string` | Absolute path to this paper's isolated workspace folder (`<work-dir>/paper-<hash>`). Omitted when input validation fails before directory creation. |
| `source` | `object` | Matched source metadata (present when recognized): `name` (`string`), `layer` (`string`, e.g., `site`), `priority` (`number`, lower values take precedence). |
| `status` | `string` | Overall status for this paper: `success`, `reused`, `partial`, or `failed`. |
| `pdf` | `object` | PDF delivery record: `name` (`"paper.pdf"`), `path` (absolute path when present), `status` (`success` \| `reused` \| `failed`), `failure` (`{ type, reason }` when failed). |
| `figures` | `array` | Native embedded figures extracted from `paper.pdf`. Each item contains `status` (`success` \| `reused` \| `failed`); succeeded items include `name`, `path`, `page` (1-based page number), and `object` (PDF object ID); failed items include `failure: { type, reason }`. |

## Examples

### 1. Full Success (`status: "success"`)

```json
[
  {
    "link": "https://arxiv.org/abs/1706.03762",
    "directory": "/path/to/work-dir/paper-a7468c68516526913141989e07fcccd64bf51644bd7287e30a432b7a17265e59",
    "source": {
      "name": "arXiv.org",
      "layer": "site",
      "priority": 100
    },
    "status": "success",
    "pdf": {
      "name": "paper.pdf",
      "path": "/path/to/work-dir/paper-a7468c68516526913141989e07fcccd64bf51644bd7287e30a432b7a17265e59/paper.pdf",
      "status": "success"
    },
    "figures": [
      {
        "name": "figure-000128.png",
        "path": "/path/to/work-dir/paper-a7468c68516526913141989e07fcccd64bf51644bd7287e30a432b7a17265e59/figures/bdfaa68d8984f0dc02beaca527b76f207d99b666d31d1da728ee0728182df697/figure-000128.png",
        "page": 3,
        "object": 128,
        "status": "success"
      }
    ]
  }
]
```

> **Note**: On subsequent runs for the same URL and `-work-dir` (without `-force`), already-present files report `status: "reused"`.

### 2. Partial Success (`status: "partial"`, exit code `0`)

When `paper.pdf` succeeds or is reused, at least one figure fails to extract, exit code is still `0` and item `status` is `"partial"`:

```json
[
  {
    "link": "https://example.org/papers/sample",
    "directory": "/path/to/work-dir/paper-0123456789abcdef",
    "source": {
      "name": "Example Source",
      "layer": "site",
      "priority": 100
    },
    "status": "partial",
    "pdf": {
      "name": "paper.pdf",
      "path": "/path/to/work-dir/paper-0123456789abcdef/paper.pdf",
      "status": "reused"
    },
    "figures": [
      {
        "name": "figure-000012.png",
        "path": "/path/to/work-dir/paper-0123456789abcdef/figures/abcdef/figure-000012.png",
        "page": 2,
        "object": 12,
        "status": "success"
      },
      {
        "status": "failed",
        "failure": {
          "type": "file_unavailable",
          "reason": "Unable to extract embedded figure object (e.g., scanned page)"
        }
      }
    ]
  }
]
```

### 3. Failures (`status: "failed"`, exit code `1`)

#### Invalid Link (`invalid_link`)

```json
[
  {
    "link": "not-a-url",
    "status": "failed",
    "pdf": {
      "name": "paper.pdf",
      "status": "failed",
      "failure": {
        "type": "invalid_link",
        "reason": "请输入有效的 HTTP 或 HTTPS 论文链接"
      }
    },
    "figures": [
      {
        "status": "failed",
        "failure": {
          "type": "file_unavailable",
          "reason": "未取得 PDF，无法提取插图"
        }
      }
    ]
  }
]
```

#### Unsupported Source (`source_unsupported`) & Unavailable File (`file_unavailable`)

```json
[
  {
    "link": "https://unsupported.example.com/paper",
    "status": "failed",
    "pdf": {
      "name": "paper.pdf",
      "status": "failed",
      "failure": {
        "type": "source_unsupported",
        "reason": "..."
      }
    },
    "figures": [
      {
        "status": "failed",
        "failure": {
          "type": "file_unavailable",
          "reason": "未取得 PDF，无法提取插图"
        }
      }
    ]
  },
  {
    "link": "https://publisher.example.com/paywalled-article",
    "directory": "/path/to/work-dir/paper-fedcba9876543210",
    "source": {
      "name": "Publisher Name",
      "layer": "site",
      "priority": 100
    },
    "status": "failed",
    "pdf": {
      "name": "paper.pdf",
      "status": "failed",
      "failure": {
        "type": "file_unavailable",
        "reason": "..."
      }
    },
    "figures": [
      {
        "status": "failed",
        "failure": {
          "type": "file_unavailable",
          "reason": "未取得 PDF，无法提取插图"
        }
      }
    ]
  }
]
```

## Source Matching Layers

`paper-fetch` normalizes institutional proxy prefixes first, then matches links across three layers (choosing the lowest priority value when multiple rules match):

1. **Site-specific rules**: Exact domain/path rules for the 226 registered academic sources (`paper-fetch sources`).
2. **Platform-family rules**: Shared publishing platforms including **HighWire 2.0** (`biorxiv.org`, `medrxiv.org`, legacy `pnas.org`), **Atypon Journals** (`epubs.siam.org`, `worldscientific.com`, `science.org`, `sciencemag.org`, DOI-path `pnas.org`), **Silverchair** (`pubs.acs.org`, `academic.oup.com`), and **PKP Catalog Systems** (OJS `article/view` or `preprint/view`).
3. **Generic metadata & DOI fallback**: `unAPI`, `COinS`, `Embedded Metadata`, and `DOI` (`doi.org`, `dx.doi.org`) when higher-priority rules do not match.

## Troubleshooting

| Symptom / Code | Likely Cause | Recommended Action |
| --- | --- | --- |
| Exit `0`, item `status: "partial"` | PDF delivered or reused, but one or more figures could not be extracted (e.g., scanned page or vector-only diagram not stored as an embedded image object). | Return `pdf.path` and all succeeded figures; report the failed figure entries honestly. Read PDF pages visually if needed. |
| `invalid_link` (exit `1`) | Input is not a valid `http://` or `https://` URL. | Ask the user for a valid HTTP/HTTPS paper URL or DOI link. |
| `source_unsupported` (exit `1`) | Site is not covered by registered sources, platform families, or metadata/DOI fallback. | Run `paper-fetch sources` to verify coverage, report the original link, and ask the user for a publisher/DOI/arXiv link or local PDF. |
| `file_unavailable` on dynamic/paywalled page (exit `1`) | Missing local Chromium/Chrome, incomplete verification challenge, incomplete login, expired session, or page only has metadata without a downloadable PDF. | Check local browser availability or pass `-browser <path>`. If a visible browser window opened for login/verification, ask the user to complete it and re-run without `-force`. Note that third-party SSO cookies may not persist across sessions. |
| Exit `2` | Invalid CLI flags (e.g., flags placed after URLs, or missing argument value), invalid `-work-dir`, or write permission failure. | Place all flags before positional URLs (`paper-fetch -work-dir <dir> <url>`) and verify `-work-dir` is writable. |
