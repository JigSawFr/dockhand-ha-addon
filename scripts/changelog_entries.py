#!/usr/bin/env python3
"""Build changelog bullets from the titles of the pull requests merged since a release.

Pull requests are squash-merged, so each one is a single commit on the channel
branch whose subject is the PR title (`fix(ingress): forward the host (#55)`),
and the `Conventional title` check guarantees that subject is conventional. That
makes the first-parent history since the previous release tag a ready-made list
of changes. Only the types that change what the add-on does for a user are kept;
CI, tests, docs, chores and release plumbing stay out of the changelog Home
Assistant shows on the update screen.

Run as a script to print the bullets, or import `changelog_bullets()`.
"""
from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

REPO_URL = "https://github.com/JigSawFr/dockhand-ha-addon"

# Order is the order the bullets appear in.
USER_FACING_TYPES = ("feat", "fix", "security", "perf", "deps", "build", "revert")

SUBJECT_RE = re.compile(
    r"^(?P<type>[a-z]+)(?:\((?P<scope>[^)]+)\))?(?P<breaking>!)?:\s+(?P<text>.+?)"
    r"(?:\s+\(#(?P<pr>\d+)\))?$"
)
BETA_TAG_GLOB = "*-beta.*"
STABLE_TAG_GLOB = "v[0-9]*.[0-9]*.[0-9]*"


def _git(root: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", *args], cwd=root, text=True, capture_output=True, check=False
        )
    except OSError:
        return None
    if result.returncode != 0:
        return None
    return result.stdout


def previous_tag(root: Path, ref: str, channel: str) -> str | None:
    """The newest release tag reachable from `ref`: any tag for a beta, a stable
    tag for a stable release (which has to cover every beta since the last one)."""
    args = ["describe", "--tags", "--abbrev=0", "--match", STABLE_TAG_GLOB]
    if channel == "stable":
        args += ["--exclude", BETA_TAG_GLOB]
    out = _git(root, *args, ref)
    return out.strip() if out and out.strip() else None


def subjects_since(root: Path, ref: str, tag: str | None) -> list[str]:
    span = f"{tag}..{ref}" if tag else ref
    out = _git(root, "log", "--first-parent", "--format=%s", span)
    return [line for line in (out or "").splitlines() if line.strip()]


def format_bullet(text: str, scope: str | None, pr: str | None, breaking: bool) -> str:
    text = text.strip().rstrip(".")
    text = text[0].upper() + text[1:] if text else text
    if scope:
        text = f"{scope}: {text}"
    if breaking:
        text = f"**Breaking:** {text}"
    suffix = f" ([#{pr}]({REPO_URL}/pull/{pr}))" if pr else ""
    return f"- {text}{suffix}."


def bullets_from_subjects(subjects: list[str]) -> list[str]:
    grouped: dict[str, list[str]] = {t: [] for t in USER_FACING_TYPES}
    seen: set[str] = set()
    for subject in subjects:
        match = SUBJECT_RE.match(subject.strip())
        if not match or match["type"] not in grouped:
            continue
        bullet = format_bullet(
            match["text"], match["scope"], match["pr"], bool(match["breaking"])
        )
        if bullet in seen:
            continue
        seen.add(bullet)
        grouped[match["type"]].append(bullet)
    return [b for t in USER_FACING_TYPES for b in grouped[t]]


def changelog_bullets(root: Path, channel: str, ref: str = "HEAD") -> list[str]:
    tag = previous_tag(root, ref, channel)
    return bullets_from_subjects(subjects_since(root, ref, tag))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=Path(__file__).resolve().parents[1], type=Path)
    parser.add_argument("--channel", choices=["beta", "stable"], default="beta")
    parser.add_argument("--ref", default="HEAD")
    args = parser.parse_args()
    for bullet in changelog_bullets(args.root, args.channel, args.ref):
        print(bullet)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
