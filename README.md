# Lemo-Opuscar for Hermes

A small **Path B wrapper**: Hermes recognizes film requests through a skill, then delegates rendering to Claude Code with the official Lemo-Opuscar plugin. This repository does **not** reimplement the renderer or redistribute the upstream styles, prompts, demos, or media.

## Flow

1. Hermes loads `skills/lemo-opuscar/SKILL.md` when a user asks for a Lemo-Opuscar film.
2. The skill launches the bundled Python helper in the chosen project/output folder.
3. The helper runs `claude -p` with the request, without shell interpolation.
4. Claude Code uses the official Lemo-Opuscar plugin to create the film. Hermes checks the reported MP4 path before claiming success.

The helper does not install software, bypass Claude Code permission checks, or guarantee an MP4 if Claude Code/plugin execution fails.

## Install the Hermes skill

From a terminal with Hermes installed:

```bash
hermes skills install jr0joker69/lemo-opuscar-hermes/skills/lemo-opuscar --category creative
```

Hermes installs the skill and its referenced helper script. Alternatively, copy the entire `skills/lemo-opuscar/` directory into `$HERMES_HOME/skills/creative/lemo-opuscar/` (normally `~/.hermes/skills/creative/lemo-opuscar/`).

Restart or refresh the Hermes conversation if the new skill does not appear immediately.

## Prerequisites: Claude Code and Lemo-Opuscar

Install and authenticate Claude Code separately. Then install the official plugin using its documented commands:

```bash
claude plugin marketplace add lemomo-ai/lemo-opuscar
claude plugin install lemo-opuscar@lemolab
```

The upstream project documents Node.js 20+, `ffmpeg` 7+, and Python 3.11+ (or `uv`) as its runtime requirements. Check the upstream repository for current requirements and platform-specific notes: <https://github.com/lemomo-ai/lemo-opuscar>.

No credentials belong in this repository. The wrapper relies on Claude Code's local authentication and its ordinary permission controls.

## Use

Ask Hermes, for example:

> Make a 45-second film in the Neon Tubes style about our family coffee farm. Use a warm female narrator.

Or invoke the helper directly:

```bash
python skills/lemo-opuscar/scripts/make_film.py \
  --style "Neon Tubes" \
  --story "A short film about a family coffee farm" \
  --duration "45 seconds" \
  --narrator "warm female voice" \
  --cwd "/path/to/an/existing/output-folder"
```

On Windows, use the installed Python command (`python` or `python3`) and a valid Windows path for `--cwd`. The helper's default timeout is 7,200 seconds (two hours). Adjust with `--timeout SECONDS`. To inspect the exact prompt without starting Claude Code:

```bash
python skills/lemo-opuscar/scripts/make_film.py --style Blueprint --story "A bridge" --print-prompt
```

The helper returns Claude Code's exit status and streams its output. It does not parse or fabricate a video path; verify the MP4 exists at the path Claude Code reports.

## Safety and limitations

- The wrapper only delegates; it is not a native Hermes film engine.
- Claude Code, its plugin, and upstream dependencies must already be installed.
- The helper runs Claude Code in the selected directory. Review normal permission prompts; this project never passes a permission-bypass flag.
- Rendering may take time and use Claude Code plan/API usage and local CPU resources.
- Generated assets should be kept out of commits unless you intentionally want to publish them. This repo's ignore rules exclude common film output files.
- The upstream Lemo-Opuscar project is maintained by Lemomo/LemoLab. This wrapper is independent and not affiliated with them.

## Test

No third-party Python packages are needed for the wrapper tests:

```bash
python -m unittest discover -s tests -v
```

## Licensing

This repository's wrapper code, skill, and documentation are MIT licensed. That does **not** grant rights to upstream Lemo-Opuscar assets or generated content; consult the upstream license and any asset-specific terms before reuse or redistribution.
