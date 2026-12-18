#!/usr/bin/env python3
"""Stage and publish SwiftScholar skills to SkillHub using skillhub.json."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
DEFAULT_MANIFEST = ROOT / "skillhub.json"
DEFAULT_HOST = "https://api.skillhub.cn"

SLUG_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")

COPY_IGNORE = shutil.ignore_patterns(
    ".DS_Store",
    "Thumbs.db",
    "__pycache__",
    "*.pyc",
    ".git",
    ".idea",
    ".vscode",
    "node_modules",
)


@dataclass
class PublishResult:
    skill: str
    slug: str
    version: str
    ok: bool
    status: str
    skill_id: str = ""
    public_url: str = ""
    error: str = ""


def format_yaml_scalar(value: str) -> str:
    """Format a scalar for single-line SkillHub CLI frontmatter parsing."""
    if "\n" in value or "\r" in value:
        raise ValueError(f"Frontmatter scalar must be single-line: {value!r}")
    if '"' not in value:
        return f'"{value}"'
    if "'" not in value:
        return f"'{value}'"
    raise ValueError(
        "Frontmatter scalar cannot contain both single and double quotes "
        f"for SkillHub CLI compatibility: {value!r}"
    )


def _strip_quotes(val: str) -> str:
    if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
        return val[1:-1]
    return val


def parse_skill_md(skill_md: Path) -> tuple[dict[str, str], str]:
    """Parse YAML frontmatter and return (frontmatter_dict, verbatim_body)."""
    if not skill_md.is_file():
        raise FileNotFoundError(f"Missing SKILL.md: {skill_md}")

    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{skill_md}: missing opening '---' frontmatter delimiter")

    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError(f"{skill_md}: missing closing '---' frontmatter delimiter")

    fm: dict[str, str] = {}
    current_key: str | None = None
    block_lines: list[str] = []

    for raw_line in lines[1:end_idx]:
        raw = raw_line.rstrip("\r\n")
        if current_key is not None and (
            raw.startswith("  ") or raw.startswith("\t") or not raw.strip()
        ):
            block_lines.append(raw.strip())
            continue
        if current_key is not None:
            fm[current_key] = " ".join(part for part in block_lines if part).strip()
            current_key = None
            block_lines = []

        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in raw:
            raise ValueError(f"{skill_md}: invalid frontmatter line {raw!r}")
        key, val = raw.split(":", 1)
        key = key.strip()
        val = val.strip()
        if val in {">", "|", ">-", "|-"}:
            current_key = key
            block_lines = []
        else:
            fm[key] = _strip_quotes(val)

    if current_key is not None:
        fm[current_key] = " ".join(part for part in block_lines if part).strip()

    body = "".join(lines[end_idx + 1 :])
    return fm, body


def run_suite_validator() -> None:
    """Run scripts/sync-and-validate.py --check and abort on failure."""
    validator = ROOT / "scripts" / "sync-and-validate.py"
    if not validator.is_file():
        raise FileNotFoundError(f"Validator script missing: {validator}")
    proc = subprocess.run(
        [sys.executable, str(validator), "--check"],
        cwd=str(ROOT),
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"Suite validation failed with exit code {proc.returncode}"
        )


def load_and_validate_manifest(
    manifest_path: Path,
    version_override: str,
    host_override: str,
    skills_filter: str,
) -> tuple[str, str, list[tuple[str, dict[str, Any]]]]:
    """Load skillhub.json and validate all fields against skills/*/ directories."""
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifest file not found: {manifest_path}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict):
        raise ValueError("Manifest root must be a JSON object")

    version = (version_override or "").strip() or str(manifest.get("version") or "").strip()
    if not version or not SEMVER_RE.match(version):
        raise ValueError(f"Invalid SemVer version: {version!r}")

    host = (host_override or "").strip() or str(manifest.get("host") or DEFAULT_HOST).strip()
    if not host.startswith(("http://", "https://")):
        raise ValueError(f"Invalid SkillHub host URL: {host!r}")

    default_homepage = str(manifest.get("homepage") or "").strip()
    raw_skills = manifest.get("skills")
    if not isinstance(raw_skills, dict) or not raw_skills:
        raise ValueError("Manifest 'skills' must be a non-empty object")

    actual_dirs = {p.name for p in SKILLS_DIR.iterdir() if p.is_dir()}
    manifest_keys = set(raw_skills.keys())
    if actual_dirs != manifest_keys:
        missing = sorted(actual_dirs - manifest_keys)
        extra = sorted(manifest_keys - actual_dirs)
        raise ValueError(
            "Manifest skills mismatch against skills/: "
            f"missing_from_manifest={missing}, unknown_in_manifest={extra}"
        )

    seen_slugs: set[str] = set()
    validated: dict[str, dict[str, Any]] = {}
    for skill_name, entry in raw_skills.items():
        if not isinstance(entry, dict):
            raise ValueError(f"Manifest entry for {skill_name!r} must be an object")

        slug = str(entry.get("slug") or "").strip()
        if not slug or not SLUG_RE.match(slug) or not (2 <= len(slug) <= 128):
            raise ValueError(f"{skill_name}: invalid slug {slug!r}")
        if slug in seen_slugs:
            raise ValueError(f"Duplicate slug in manifest: {slug!r}")
        seen_slugs.add(slug)

        display_name = str(entry.get("displayName") or "").strip()
        if not display_name:
            raise ValueError(f"{skill_name}: displayName is required")

        summary = str(entry.get("summary") or "").strip()
        if not summary:
            raise ValueError(f"{skill_name}: summary is required")

        tags = entry.get("tags", [])
        if not isinstance(tags, list) or not all(isinstance(t, str) and t.strip() for t in tags):
            raise ValueError(f"{skill_name}: tags must be a list of non-empty strings")
        clean_tags: list[str] = []
        for tag in tags:
            t = tag.strip()
            if any(ch in t for ch in (",", "[", "]", "\n", "\r")):
                raise ValueError(f"{skill_name}: invalid characters in tag {t!r}")
            clean_tags.append(t)

        homepage = str(entry.get("homepage") or default_homepage).strip()
        validated[skill_name] = {
            "slug": slug,
            "displayName": display_name,
            "summary": summary,
            "tags": clean_tags,
            "homepage": homepage,
        }

    if skills_filter.strip():
        requested = [s.strip() for s in skills_filter.split(",") if s.strip()]
        if not requested:
            raise ValueError("--skills filter produced an empty list")
        selected: list[tuple[str, dict[str, Any]]] = []
        seen_req: set[str] = set()
        for name in requested:
            if name not in validated:
                raise ValueError(
                    f"Unknown skill {name!r} in --skills; valid choices: {sorted(validated)}"
                )
            if name not in seen_req:
                seen_req.add(name)
                selected.append((name, validated[name]))
    else:
        selected = [(name, validated[name]) for name in raw_skills.keys()]

    return version, host.rstrip("/"), selected


def resolve_skillhub_cli(cli_arg: str) -> Path | None:
    """Resolve user-supplied or system-installed SkillHub CLI path."""
    if cli_arg.strip():
        p = Path(cli_arg).expanduser().resolve()
        if not p.is_file():
            raise FileNotFoundError(f"Specified SkillHub CLI does not exist: {p}")
        return p

    which = shutil.which("skillhub")
    if which:
        return Path(which)

    fallback = Path.home() / ".local" / "bin" / "skillhub"
    if fallback.is_file():
        return fallback

    return None


def verify_token(host: str, skip_auth_check: bool) -> str:
    """Validate SKILLHUB_TOKEN from env and optionally verify via /api/v1/auth/me."""
    token = os.environ.get("SKILLHUB_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "SKILLHUB_TOKEN environment variable is required when not using --dry-run."
        )
    if not token.startswith("skh_"):
        raise RuntimeError(
            "SKILLHUB_TOKEN must start with 'skh_' (personal SkillHub community API token)."
        )

    if skip_auth_check:
        return token

    url = f"{host.rstrip('/')}/api/v1/auth/me"
    req = urllib.request.Request(
        url,
        method="GET",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
            "User-Agent": "swiftscholar-cd/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.loads((resp.read() or b"{}").decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body_snippet = ""
        try:
            body_snippet = (exc.read() or b"").decode("utf-8", errors="replace")[:300]
        except Exception:
            pass
        raise RuntimeError(
            f"SkillHub token verification failed (HTTP {exc.code}): {body_snippet}"
        ) from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"SkillHub auth check network error: {exc.reason}") from exc

    user_info = payload.get("user") if isinstance(payload.get("user"), dict) else payload
    handle = user_info.get("handle") or "<unknown>"
    user_id = user_info.get("id") or user_info.get("userId") or "<unknown>"
    print(f"Authenticated with SkillHub as handle={handle} (userId={user_id})")
    return token


def stage_skill(
    skill_name: str,
    meta: dict[str, Any],
    version: str,
    staging_root: Path,
) -> Path:
    """Copy skills/<name>/ to staging_root and render SkillHub-compatible SKILL.md."""
    src_dir = SKILLS_DIR / skill_name
    if not src_dir.is_dir():
        raise FileNotFoundError(f"Missing skill directory: {src_dir}")

    fm, body = parse_skill_md(src_dir / "SKILL.md")
    name = fm.get("name", "").strip()
    description = fm.get("description", "").strip()
    if name != skill_name:
        raise ValueError(f"{skill_name}: SKILL.md frontmatter name={name!r} != {skill_name!r}")
    if not description:
        raise ValueError(f"{skill_name}: SKILL.md description is empty")

    staged_dir = staging_root / skill_name
    shutil.copytree(src_dir, staged_dir, ignore=COPY_IGNORE)

    fm_lines = [
        "---",
        f"name: {format_yaml_scalar(name)}",
        f"slug: {format_yaml_scalar(meta['slug'])}",
        f"version: {format_yaml_scalar(version)}",
        f"displayName: {format_yaml_scalar(meta['displayName'])}",
        f"summary: {format_yaml_scalar(meta['summary'])}",
        f"description: {format_yaml_scalar(description)}",
    ]
    if meta["tags"]:
        formatted_tags = ", ".join(format_yaml_scalar(t) for t in meta["tags"])
        fm_lines.append(f"tags: [{formatted_tags}]")

    license_val = fm.get("license", "").strip()
    if license_val:
        fm_lines.append(f"license: {format_yaml_scalar(license_val)}")

    homepage = meta.get("homepage", "").strip()
    if homepage:
        fm_lines.append(f"homepage: {format_yaml_scalar(homepage)}")

    fm_lines.append("---")

    staged_skill_md = staged_dir / "SKILL.md"
    header = "\n".join(fm_lines)
    if not body:
        rendered = header + "\n"
    elif body.startswith(("\n", "\r\n")):
        rendered = header + "\n" + body
    else:
        rendered = header + "\n\n" + body
    staged_skill_md.write_text(rendered, encoding="utf-8")
    return staged_dir


def _build_cli_cmd(cli_path: Path) -> list[str]:
    if cli_path.suffix == ".py":
        return [sys.executable, str(cli_path)]
    return [str(cli_path)]


def _parse_cli_json(stdout: str) -> dict[str, Any]:
    text = stdout.strip()
    if not text:
        return {}
    try:
        parsed = json.loads(text)
        return parsed if isinstance(parsed, dict) else {}
    except json.JSONDecodeError:
        for line in reversed(text.splitlines()):
            line = line.strip()
            if not line:
                continue
            try:
                parsed = json.loads(line)
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError:
                continue
    return {}


def _extract_retry_after(parsed: dict[str, Any]) -> int:
    body = parsed.get("body") if isinstance(parsed.get("body"), dict) else {}
    raw = parsed.get("retryAfter") if "retryAfter" in parsed else body.get("retryAfter")
    try:
        val = int(float(raw)) if raw is not None else 65
    except (TypeError, ValueError):
        val = 65
    return min(max(val, 5), 180) + 2


def run_skillhub_publish(
    cli_path: Path,
    staged_dir: Path,
    skill_name: str,
    meta: dict[str, Any],
    version: str,
    changelog: str,
    host: str,
    dry_run: bool,
    token: str | None,
    max_retries: int,
) -> PublishResult:
    """Invoke SkillHub CLI publish for a staged skill with 429 retry handling."""
    cmd = [
        *_build_cli_cmd(cli_path),
        "--skip-self-upgrade",
        "publish",
        str(staged_dir),
        "--version",
        version,
        "--changelog",
        changelog,
        "--host",
        host,
        "--json",
    ]
    if dry_run:
        cmd.append("--dry-run")

    env = os.environ.copy()
    if not dry_run and token:
        env["SKILLHUB_TOKEN"] = token

    attempts = 1 if dry_run else max(1, max_retries + 1)
    last_error = ""
    last_status = ""

    for attempt in range(1, attempts + 1):
        proc = subprocess.run(
            cmd,
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )
        parsed = _parse_cli_json(proc.stdout)

        if proc.returncode == 0:
            if dry_run:
                if parsed.get("dryRun") is True:
                    return PublishResult(
                        skill=skill_name,
                        slug=str(parsed.get("slug") or meta["slug"]),
                        version=str(parsed.get("version") or version),
                        ok=True,
                        status="dry-run",
                    )
                return PublishResult(
                    skill=skill_name,
                    slug=meta["slug"],
                    version=version,
                    ok=False,
                    status="unexpected-output",
                    error=proc.stdout.strip() or "Missing dryRun=true in CLI JSON output",
                )

            if parsed.get("success") is not False:
                return PublishResult(
                    skill=skill_name,
                    slug=meta["slug"],
                    version=version,
                    ok=True,
                    status=str(parsed.get("status") or "submitted"),
                    skill_id=str(parsed.get("skillId") or ""),
                    public_url=str(parsed.get("publicUrl") or ""),
                )

        http_status = parsed.get("status")
        last_status = str(http_status or f"exit-{proc.returncode}")
        last_error = str(
            parsed.get("error")
            or proc.stderr.strip()
            or proc.stdout.strip()
            or f"CLI exited with code {proc.returncode}"
        )

        if not dry_run and http_status == 429 and attempt < attempts:
            wait_sec = _extract_retry_after(parsed)
            print(
                f"Rate limited (429) publishing {meta['slug']} "
                f"(attempt {attempt}/{attempts}); sleeping {wait_sec}s before retry..."
            )
            time.sleep(wait_sec)
            continue
        break

    return PublishResult(
        skill=skill_name,
        slug=meta["slug"],
        version=version,
        ok=False,
        status=last_status,
        error=last_error,
    )


def format_summary_markdown(results: list[PublishResult], dry_run: bool) -> str:
    mode = "Dry-run" if dry_run else "Publish"
    lines = [
        f"## SkillHub {mode} Summary",
        "",
        "| Skill | Slug | Version | Result | Status | Detail |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for res in results:
        outcome = "PASS" if res.ok else "FAIL"
        detail = res.public_url or (f"skillId={res.skill_id}" if res.skill_id else "") or res.error or "-"
        detail_escaped = detail.replace("|", "\\|").replace("\n", " ")
        lines.append(
            f"| `{res.skill}` | `{res.slug}` | `{res.version}` | {outcome} | `{res.status}` | {detail_escaped} |"
        )
    lines.append("")
    return "\n".join(lines)


def write_summary(results: list[PublishResult], dry_run: bool, summary_file: str) -> None:
    print()
    for res in results:
        outcome = "PASS" if res.ok else "FAIL"
        extra = res.public_url or res.skill_id or res.error
        suffix = f" ({extra})" if extra else ""
        print(f"[{outcome}] {res.skill} -> {res.slug}@{res.version} status={res.status}{suffix}")

    if summary_file.strip():
        target = Path(summary_file)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("a", encoding="utf-8") as fh:
            fh.write(format_summary_markdown(results, dry_run))


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        default=str(DEFAULT_MANIFEST),
        help="Path to skillhub.json manifest",
    )
    parser.add_argument(
        "--version",
        default="",
        help="Optional SemVer override (defaults to skillhub.json version)",
    )
    parser.add_argument(
        "--skills",
        default="",
        help="Comma-separated skill directory names to publish (defaults to all)",
    )
    parser.add_argument(
        "--changelog",
        default="",
        help="Release changelog text passed to skillhub publish",
    )
    parser.add_argument(
        "--host",
        default="",
        help="SkillHub API host override (defaults to skillhub.json host)",
    )
    parser.add_argument(
        "--cli",
        default="",
        help="Path to skillhub executable or skills_store_cli.py",
    )
    parser.add_argument(
        "--require-cli",
        action="store_true",
        help="Fail if the SkillHub CLI cannot be found even in --dry-run mode",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Stage and validate without uploading to SkillHub",
    )
    parser.add_argument(
        "--skip-validate",
        action="store_true",
        help="Skip running scripts/sync-and-validate.py --check",
    )
    parser.add_argument(
        "--skip-auth-check",
        action="store_true",
        help="Skip preflight GET /api/v1/auth/me check before publishing",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=5.0,
        help="Seconds to sleep between consecutive publishes in non-dry-run mode (default: 5.0)",
    )
    parser.add_argument(
        "--max-retries",
        type=int,
        default=3,
        help="Max retries per skill on HTTP 429 rate limit (default: 3)",
    )
    parser.add_argument(
        "--summary-file",
        default="",
        help="Optional file path (e.g. $GITHUB_STEP_SUMMARY) to append Markdown summary",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if not args.skip_validate:
        run_suite_validator()

    version, host, selected_skills = load_and_validate_manifest(
        manifest_path=Path(args.manifest).resolve(),
        version_override=args.version,
        host_override=args.host,
        skills_filter=args.skills,
    )
    changelog = (args.changelog or "").strip() or f"Release v{version} from psychoscales/swiftscholar"

    cli_path = resolve_skillhub_cli(args.cli)
    if cli_path is None:
        if not args.dry_run or args.require_cli:
            raise RuntimeError(
                "SkillHub CLI not found. Install it via: "
                "curl -fsSL https://skillhub.cn/install/install.sh | bash -s -- --cli-only --no-skills --no-self-upgrade"
            )

    token: str | None = None
    if not args.dry_run:
        token = verify_token(host, skip_auth_check=args.skip_auth_check)

    results: list[PublishResult] = []
    with tempfile.TemporaryDirectory(prefix="swiftscholar-skillhub-") as tmp:
        staging_root = Path(tmp)
        for idx, (skill_name, meta) in enumerate(selected_skills):
            staged_dir = stage_skill(skill_name, meta, version, staging_root)
            if cli_path is None:
                results.append(
                    PublishResult(
                        skill=skill_name,
                        slug=meta["slug"],
                        version=version,
                        ok=True,
                        status="staged-only",
                    )
                )
                continue

            res = run_skillhub_publish(
                cli_path=cli_path,
                staged_dir=staged_dir,
                skill_name=skill_name,
                meta=meta,
                version=version,
                changelog=changelog,
                host=host,
                dry_run=args.dry_run,
                token=token,
                max_retries=args.max_retries,
            )
            results.append(res)

            if not args.dry_run and args.delay > 0 and idx < len(selected_skills) - 1:
                time.sleep(args.delay)

    write_summary(results, dry_run=args.dry_run, summary_file=args.summary_file)
    return 0 if all(r.ok for r in results) else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
