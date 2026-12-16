#!/usr/bin/env python3
"""Verify that no secrets or sensitive patterns are committed to the repository.

Usage:
    python scripts/verify_no_secrets.py
    python scripts/verify_no_secrets.py --strict
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Sequence

# Patterns that indicate potential secrets or sensitive data
SECRET_PATTERNS = [
    # OpenAI keys
    (r"sk-[a-zA-Z0-9]{32,}", "OpenAI API key"),
    # Tavily keys
    (r"tvly-[a-zA-Z0-9]{32,}", "Tavily API key"),
    # Supabase keys (anonymized patterns)
    (r"eyJ[a-zA-Z0-9_-]+\.eyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+", "Potential JWT token"),
    # Generic API keys
    (r'''(?i)api[_-]?key["'\s:=]+["'a-zA-Z0-9_\-]{20,}''', "Potential API key assignment"),
    (r'''(?i)secret[_-]?key["'\s:=]+["'a-zA-Z0-9_\-]{20,}''', "Potential secret key assignment"),
    (r'''(?i)password["'\s:=]+["'a-zA-Z0-9_\-]{8,}''', "Potential password assignment"),
    (r'''(?i)token["'\s:=]+["'a-zA-Z0-9_\-]{20,}''', "Potential token assignment"),
    # AWS credentials
    (r"AKIA[0-9A-Z]{16}", "AWS Access Key ID"),
    (r'''(?i)aws[_-]?secret[_-]?access[_-]?key["'\s:=]+["'a-zA-Z0-9_\-]{20,}''', "AWS Secret Access Key"),
    # Generic private keys
    (r"-----BEGIN (PRIVATE|RSA|DSA|EC|OPENSSH) KEY-----", "Private key block"),
    # Connection strings with passwords
    (r"(?i)postgresql://[^:]+:([^@]+)@", "Database connection string with password"),
    (r"(?i)mongodb://[^:]+:([^@]+)@", "MongoDB connection string with password"),
    # Environment files with values (allow .env.example without values)
    (r"^\s*[A-Z_]+=\s*[^\s#'].*[^\s#']\s*$", "Non-empty environment variable assignment"),
]

# Files that are allowed to contain certain patterns
ALLOWED_FILES = {
    ".env.example",
    ".gitignore",
    "*.md",
    "*.txt",
    "LICENSE",
}

# Patterns allowed in .env.example
ENV_EXAMPLE_ALLOWED_PATTERNS = [
    r"^\s*[A-Z_]+=\s*$",  # Empty value
    r"^\s*[A-Z_]+=\s*\"\$",  # Reference to another variable
    r"^\s*[A-Z_]+=",  # Just key with no value (will be filled later)
]


def check_file_for_secrets(
    file_path: Path,
    strict: bool = False,
    include_comments: bool = False,
) -> list[tuple[int, str, str]]:
    """Check a single file for secret patterns.

    Returns a list of (line_number, pattern_description, line_content).
    """
    findings: list[tuple[int, str, str]] = []

    try:
        content = file_path.read_text(encoding="utf-8", errors="replace")
    except (OSError, UnicodeDecodeError):
        return findings

    lines = content.splitlines(keepends=True)

    for line_num, line in enumerate(lines, start=1):
        # Skip comments unless strict mode
        stripped = line.strip()

        # Skip empty lines
        if not stripped:
            continue

        # In non-strict mode, skip comments
        if not strict and (stripped.startswith("#") or stripped.startswith("//")):
            continue

        # Check each pattern
        for pattern, description in SECRET_PATTERNS:
            # Special handling for .env.example
            if file_path.name == ".env.example":
                # Check if line matches allowed patterns
                allowed = False
                for allowed_pattern in ENV_EXAMPLE_ALLOWED_PATTERNS:
                    if re.match(allowed_pattern, stripped):
                        allowed = True
                        break
                if allowed:
                    continue

            if re.search(pattern, line):
                findings.append((line_num, description, line.rstrip()))

    return findings


def find_git_tracked_files(root: Path) -> list[Path]:
    """Find all files tracked by git in the repository."""
    import subprocess

    try:
        result = subprocess.run(
            ["git", "ls-files"],
            cwd=root,
            capture_output=True,
            text=True,
            check=True,
        )
        files = result.stdout.strip().split("\n")
        return [root / f for f in files if f]
    except (subprocess.CalledProcessError, FileNotFoundError):
        # Fallback: walk the directory
        return list(root.rglob("*"))


def verify_no_secrets(
    root: Path,
    strict: bool = False,
    include_comments: bool = False,
) -> bool:
    """Verify no secrets are present in the repository.

    Returns True if no secrets found, False otherwise.
    """
    findings: list[tuple[Path, int, str, str]] = []

    git_files = find_git_tracked_files(root)
    for file_path in git_files:
        if not file_path.is_file():
            continue

        # Check file type
        file_findings = check_file_for_secrets(
            file_path, strict=strict, include_comments=include_comments
        )

        for line_num, description, line_content in file_findings:
            findings.append((file_path, line_num, description, line_content))

    if findings:
        print("=" * 70)
        print("SECRETS DETECTED")
        print("=" * 70)

        for file_path, line_num, description, line_content in findings:
            relative_path = file_path.relative_to(root)
            print(f"\nFile: {relative_path}:{line_num}")
            print(f"Pattern: {description}")
            print(f"Line: {line_content}")

        print("\n" + "=" * 70)
        print(f"Total secrets found: {len(findings)}")
        print("=" * 70)
        return False

    print("✓ No secrets detected in tracked files.")
    return True


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify no secrets are committed to the repository."
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Check comments and documentation for secrets.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Root directory of the repository.",
    )
    args = parser.parse_args(argv)

    success = verify_no_secrets(
        root=args.root,
        strict=args.strict,
    )

    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
