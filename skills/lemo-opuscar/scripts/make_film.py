#!/usr/bin/env python3
"""Safely hand a film request to an installed Claude Code CLI/plugin."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Sequence


PLUGIN_SKILL = "/lemo-opuscar:lemo-opuscar"


def build_prompt(style: str, story: str, duration: str, narrator: str | None) -> str:
    details = [
        f"Style: {style}",
        f"Story/topic: {story}",
        f"Target duration: {duration}",
        f"Narration: {narrator or 'Choose a suitable narration approach; narration is optional.'}",
    ]
    return (
        f"Use the installed Lemo-Opuscar Claude Code plugin skill ({PLUGIN_SKILL}) to create this film. "
        "If the skill/plugin is unavailable, stop and report that prerequisite; do not substitute a different video pipeline.\n\n"
        + "\n".join(details)
        + "\n\nSave the project/source and final MP4 in the current working directory. "
        "Use sensible defaults for any optional decisions. When finished, report the exact path to the MP4 "
        "and whether it exists. Do not claim a render succeeded unless you verified the file."
    )


def positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a whole number of seconds") from exc
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1 second")
    return number


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Ask Claude Code with the Lemo-Opuscar plugin to render a short film."
    )
    parser.add_argument("--style", required=True, help="Lemo-Opuscar style name")
    parser.add_argument("--story", required=True, help="Film topic or story")
    parser.add_argument("--duration", default="30 seconds", help="Requested length (default: 30 seconds)")
    parser.add_argument("--narrator", help="Optional narration/voice direction")
    parser.add_argument("--cwd", type=Path, default=Path.cwd(), help="Project/output folder (default: current folder)")
    parser.add_argument("--timeout", type=positive_int, default=7200, help="Maximum run time in seconds (default: 7200)")
    parser.add_argument("--print-prompt", action="store_true", help="Print the exact prompt without launching Claude Code")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = make_parser().parse_args(argv)
    prompt = build_prompt(args.style, args.story, args.duration, args.narrator)

    if args.print_prompt:
        print(prompt)
        return 0

    working_dir = args.cwd.expanduser().resolve()
    if not working_dir.is_dir():
        print(f"Error: working directory does not exist or is not a directory: {working_dir}", file=sys.stderr)
        return 2

    claude = shutil.which("claude")
    if claude is None:
        print(
            "Error: Claude Code CLI was not found on PATH. This wrapper calls it with `claude -p`. "
            "Install/sign in to Claude Code and install the Lemo-Opuscar plugin first; see "
            "https://github.com/lemomo-ai/lemo-opuscar. No software was installed by this script.",
            file=sys.stderr,
        )
        return 127

    print(f"Launching Claude Code in: {working_dir}", file=sys.stderr)
    try:
        completed = subprocess.run(
            [claude, "-p", prompt],
            cwd=str(working_dir),
            timeout=args.timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        print(f"Error: Claude Code exceeded the {args.timeout}-second timeout.", file=sys.stderr)
        return 124
    except OSError as exc:
        print(f"Error: could not start Claude Code: {exc}", file=sys.stderr)
        return 126
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
