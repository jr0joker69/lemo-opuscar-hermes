---
name: lemo-opuscar
description: "Use when creating a film with Lemo-Opuscar via Claude Code."
license: MIT
metadata:
  hermes:
    tags: [film, video, claude-code, lemo-opuscar, creative]
    author: "jr0joker69"
---

## When to Use

Load this skill when the user asks to make or render a short film using a named Lemo-Opuscar style.

# Lemo-Opuscar through Claude Code

This is a **Hermes wrapper skill**, not a native video renderer. It delegates film work to the official Lemo-Opuscar skill installed in Claude Code.

## Workflow

1. Identify the requested style, story/topic, approximate duration, narration preference, and desired output folder. Use sensible defaults for optional details; ask only if a missing detail prevents a useful result.
2. Check that the `claude` CLI is available. Do not install software or plugins automatically. If it is missing, explain the setup steps in the repository README.
3. Invoke the bundled helper, quoting user-supplied values safely and using the active terminal's Python command:

   ```bash
   python "${HERMES_SKILL_DIR}/scripts/make_film.py" \
     --style "Neon Tubes" \
     --story "A short film about a family coffee farm" \
     --duration "45 seconds" \
     --narrator "warm female voice" \
     --cwd "<existing-output-project-folder>"
   ```

   Omit `--narrator` if not requested. The helper calls `claude -p` with an argument array (no shell interpolation), runs from the chosen folder, and has a two-hour timeout by default. For a preview without launching Claude Code, add `--print-prompt`.
4. Let Claude Code's normal permission controls operate. Never pass flags that bypass permissions. If the plugin is missing or Claude Code reports an error, relay that plainly; do not fall back to a made-up renderer.
5. When Claude Code reports completion, verify the exact MP4 path exists before saying a film was created. Also report any incomplete source/render steps.

## Prerequisites

- Claude Code CLI installed and authenticated
- Official Lemo-Opuscar Claude Code plugin installed (instructions in the repository README)
- The upstream plugin's documented dependencies, including Node.js, `ffmpeg`, and Python

The user may install the Hermes skill from the public repository using:

```bash
hermes skills install jr0joker69/lemo-opuscar-hermes/skills/lemo-opuscar --category creative
```

This skill does not contain or redistribute the upstream style library, demo films, or assets. It delegates to the upstream plugin and keeps the rendering work in the selected working folder.
