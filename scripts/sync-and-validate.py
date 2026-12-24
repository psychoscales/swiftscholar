#!/usr/bin/env python3
"""Sync shared references into SwiftScholar skills and validate suite invariants."""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
SHARED_REFS_DIR = ROOT / "_shared" / "references"

MAX_SKILL_LINES = 150

SHARED_SYNC_MAP: dict[str, list[str]] = {
    "swiftscholar": [],
    "swiftscholar-read": [
        "fidelity-guardrails.md",
        "table-html.md",
        "terminology.md",
        "checklist.md",
    ],
    "swiftscholar-zotero": [
        "fidelity-guardrails.md",
        "table-html.md",
        "terminology.md",
        "checklist.md",
    ],
    "swiftscholar-compare": [
        "fidelity-guardrails.md",
        "table-html.md",
    ],
    "swiftscholar-digest": [
        "fidelity-guardrails.md",
    ],
    "swiftscholar-migrate": [
        "fidelity-guardrails.md",
        "table-html.md",
    ],
    "swiftscholar-exam": [
        "fidelity-guardrails.md",
    ],
}

FORBIDDEN_CLI_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("-work-dir flag", re.compile(r"(?<!\w)-work-dir\b")),
    ("--work-dir flag", re.compile(r"--work-dir\b")),
    ("--force flag", re.compile(r"(?<!\w)--force\b")),
    ("--browser flag", re.compile(r"(?<!\w)--browser\b")),
    ("VOWBOOK_STATE_DIR env", re.compile(r"\bVOWBOOK_STATE_DIR\b")),
    ("VOWBOOK_INTERACTIVE env", re.compile(r"\bVOWBOOK_INTERACTIVE\b")),
    ("hardcoded vowbook-paper-fetch subcommand", re.compile(r"\b(?:vowbook-)?paper-fetch\s+sources\b")),
    ("hardcoded vowbook-rss subcommand", re.compile(r"\bvowbook-rss\s+(?:feed|fetch|unread|mark-read)\b")),
    ("hardcoded vowbook-practice subcommand", re.compile(r"\bvowbook-practice\s+(?:set|run|history)\b")),
    ("hardcoded zotero flag", re.compile(r"\bzotero\s+--")),
]

FENCE_RE = re.compile(r"^(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def sync_shared_references() -> None:
    """Copy canonical files from _shared/references/ into each skill's references/."""
    for skill_name, files in SHARED_SYNC_MAP.items():
        skill_dir = SKILLS_DIR / skill_name
        if not skill_dir.is_dir():
            raise FileNotFoundError(f"Expected skill directory missing: {skill_dir}")
        if not files:
            continue
        target_refs = skill_dir / "references"
        target_refs.mkdir(parents=True, exist_ok=True)
        for fname in files:
            src = SHARED_REFS_DIR / fname
            if not src.is_file():
                raise FileNotFoundError(f"Shared reference missing: {src}")
            dst = target_refs / fname
            shutil.copyfile(src, dst)


def parse_frontmatter(text: str) -> tuple[dict[str, str], list[str]]:
    """Parse minimal YAML frontmatter from SKILL.md using stdlib only."""
    lines = text.splitlines()
    errors: list[str] = []
    if not lines or lines[0].strip() != "---":
        return {}, ["missing opening '---' YAML frontmatter delimiter"]

    end_idx: int | None = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return {}, ["missing closing '---' YAML frontmatter delimiter"]

    fm: dict[str, str] = {}
    current_key: str | None = None
    block_lines: list[str] = []
    for raw in lines[1:end_idx]:
        if current_key is not None and (raw.startswith("  ") or raw.startswith("\t") or not raw.strip()):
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
            errors.append(f"invalid frontmatter line: {raw!r}")
            continue
        key, val = raw.split(":", 1)
        key = key.strip()
        val = val.strip()
        if val in {">", "|", ">-", "|-"}:
            current_key = key
            block_lines = []
        else:
            if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                val = val[1:-1]
            fm[key] = val

    if current_key is not None:
        fm[current_key] = " ".join(part for part in block_lines if part).strip()

    return fm, errors


def strip_fenced_blocks(lines: list[str]) -> list[tuple[int, str]]:
    """Return 1-based (lineno, line) pairs excluding fenced code blocks."""
    out: list[tuple[int, str]] = []
    fence_char: str | None = None
    fence_len = 0
    for idx, line in enumerate(lines, start=1):
        m = FENCE_RE.match(line.lstrip())
        if m:
            token = m.group(1)
            if fence_char is None:
                fence_char = token[0]
                fence_len = len(token)
                continue
            if token[0] == fence_char and len(token) >= fence_len and line.strip() == token:
                fence_char = None
                fence_len = 0
                continue
        if fence_char is None:
            out.append((idx, line))
    return out


def is_external_or_special_target(target: str) -> bool:
    """Return True if a Markdown link target is non-relative or external."""
    lower = target.lower()
    return (
        not target
        or target.startswith("#")
        or target.startswith("~/")
        or lower.startswith("http://")
        or lower.startswith("https://")
        or lower.startswith("mailto:")
        or lower.startswith("file://")
    )


def validate_all() -> tuple[list[str], list[str]]:
    """Run all 5 validation checks across skills/ and _shared/references/."""
    errors: list[str] = []
    report_lines: list[str] = []

    if not SKILLS_DIR.is_dir():
        return [f"Missing skills directory: {SKILLS_DIR}"], report_lines

    actual_skills = sorted(p.name for p in SKILLS_DIR.iterdir() if p.is_dir())
    expected_skills = sorted(SHARED_SYNC_MAP.keys())
    if actual_skills != expected_skills:
        errors.append(
            f"Skill directory mismatch: found {actual_skills}, expected {expected_skills}"
        )

    for skill_name in actual_skills:
        skill_dir = (SKILLS_DIR / skill_name).resolve()
        skill_md = skill_dir / "SKILL.md"
        skill_errs: list[str] = []

        # 1. Frontmatter check
        if not skill_md.is_file():
            skill_errs.append(f"missing {skill_md}")
        else:
            text = skill_md.read_text(encoding="utf-8")
            lines = text.splitlines()
            fm, fm_errs = parse_frontmatter(text)
            skill_errs.extend(f"SKILL.md: {e}" for e in fm_errs)
            if fm.get("name") != skill_name:
                skill_errs.append(
                    f"SKILL.md frontmatter name={fm.get('name')!r} != directory {skill_name!r}"
                )
            if not fm.get("description", "").strip():
                skill_errs.append("SKILL.md frontmatter description is empty")

            # 2. Line count check
            if len(lines) > MAX_SKILL_LINES:
                skill_errs.append(
                    f"SKILL.md has {len(lines)} lines (limit {MAX_SKILL_LINES})"
                )

        # 3 & 5. Link integrity & zero hardcoded CLI flags/subcommands/env vars across all .md files in skill_dir
        md_files = sorted(skill_dir.rglob("*.md"))
        for md_file in md_files:
            rel_md = md_file.relative_to(ROOT)
            raw_lines = md_file.read_text(encoding="utf-8").splitlines()

            # Check 5 on ALL lines (including inside code blocks/templates)
            for lineno, line in enumerate(raw_lines, start=1):
                for label, pattern in FORBIDDEN_CLI_PATTERNS:
                    m = pattern.search(line)
                    if m:
                        skill_errs.append(
                            f"{rel_md}:{lineno}: forbidden CLI token ({label}): {m.group(0)!r}"
                        )

            # Check 3 on prose outside fenced code blocks & inline code spans
            for lineno, line in strip_fenced_blocks(raw_lines):
                cleaned = INLINE_CODE_RE.sub("", line)
                for m in MD_LINK_RE.finditer(cleaned):
                    raw_target = m.group(1).strip()
                    if raw_target.startswith("<") and raw_target.endswith(">"):
                        raw_target = raw_target[1:-1].strip()
                    # Strip optional title after whitespace if present
                    target_no_title = raw_target.split()[0] if raw_target else ""
                    if is_external_or_special_target(target_no_title):
                        continue
                    target_path_str = target_no_title.split("#", 1)[0].split("?", 1)[0]
                    if not target_path_str:
                        continue
                    resolved = (md_file.parent / target_path_str).resolve()
                    try:
                        resolved.relative_to(skill_dir)
                    except ValueError:
                        skill_errs.append(
                            f"{rel_md}:{lineno}: cross-skill or outside relative link {target_no_title!r}"
                        )
                        continue
                    if not resolved.exists():
                        skill_errs.append(
                            f"{rel_md}:{lineno}: broken relative link {target_no_title!r}"
                        )

        # 4. Shared references byte-for-byte parity
        for fname in SHARED_SYNC_MAP.get(skill_name, []):
            src = SHARED_REFS_DIR / fname
            dst = skill_dir / "references" / fname
            if not src.is_file():
                skill_errs.append(f"missing canonical shared file {src.relative_to(ROOT)}")
            elif not dst.is_file():
                skill_errs.append(f"missing synced shared file {dst.relative_to(ROOT)}")
            elif src.read_bytes() != dst.read_bytes():
                skill_errs.append(
                    f"out-of-sync shared file {dst.relative_to(ROOT)} != {src.relative_to(ROOT)}"
                )

        if skill_errs:
            errors.extend(skill_errs)
            report_lines.append(f"FAIL {skill_name} ({len(skill_errs)} issue(s))")
        else:
            line_count = len(skill_md.read_text(encoding="utf-8").splitlines())
            report_lines.append(
                f"PASS {skill_name} (SKILL.md: {line_count}/{MAX_SKILL_LINES} lines, {len(md_files)} md files)"
            )

    return errors, report_lines


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--sync",
        action="store_true",
        help="Sync _shared/references/* into each skill's references/ and validate",
    )
    group.add_argument(
        "--check",
        action="store_true",
        help="Validate without modifying files (default)",
    )
    args = parser.parse_args()

    if args.sync:
        sync_shared_references()

    errors, report_lines = validate_all()
    for line in report_lines:
        print(line)

    if errors:
        print("\nValidation errors:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("\nAll validation checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
