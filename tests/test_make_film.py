import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "lemo-opuscar" / "scripts"))

import make_film  # noqa: E402  # pyright: ignore[reportMissingImports]


class MakeFilmTests(unittest.TestCase):
    def test_prompt_contains_requested_film_details_and_plugin_entrypoint(self):
        prompt = make_film.build_prompt(
            style="Neon Tubes",
            story="A night market in Dhaka",
            duration="45 seconds",
            narrator="warm female voice",
        )
        self.assertIn("/lemo-opuscar:lemo-opuscar", prompt)
        self.assertIn("Neon Tubes", prompt)
        self.assertIn("A night market in Dhaka", prompt)
        self.assertIn("45 seconds", prompt)
        self.assertIn("warm female voice", prompt)
        self.assertIn("exact path", prompt.lower())

    def test_print_prompt_does_not_call_claude(self):
        stdout = io.StringIO()
        with mock.patch.object(sys, "argv", [
            "make_film.py", "--style", "Blueprint", "--story", "A bridge", "--print-prompt"
        ]), mock.patch.object(make_film.shutil, "which") as which, contextlib.redirect_stdout(stdout):
            result = make_film.main()
        self.assertEqual(result, 0)
        self.assertIn("A bridge", stdout.getvalue())
        which.assert_not_called()

    def test_invokes_claude_without_shell_and_in_requested_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            argv = [
                "make_film.py", "--style", "Swiss Motion Graphics", "--story", "Tea harvest",
                "--cwd", directory, "--timeout", "90",
            ]
            completed = subprocess.CompletedProcess(args=[], returncode=0)
            with mock.patch.object(sys, "argv", argv), \
                 mock.patch.object(make_film.shutil, "which", return_value="/fake/bin/claude"), \
                 mock.patch.object(make_film.subprocess, "run", return_value=completed) as run:
                result = make_film.main()
        self.assertEqual(result, 0)
        args, kwargs = run.call_args
        self.assertEqual(args[0][0:2], ["/fake/bin/claude", "-p"])
        self.assertIn("Swiss Motion Graphics", args[0][2])
        self.assertIn("Tea harvest", args[0][2])
        self.assertEqual(kwargs["cwd"], os.path.realpath(directory))
        self.assertEqual(kwargs["timeout"], 90)
        self.assertNotIn("shell", kwargs)

    def test_missing_claude_returns_actionable_error(self):
        stderr = io.StringIO()
        with mock.patch.object(sys, "argv", [
            "make_film.py", "--style", "Blueprint", "--story", "A bridge"
        ]), mock.patch.object(make_film.shutil, "which", return_value=None), \
             contextlib.redirect_stderr(stderr):
            result = make_film.main()
        self.assertEqual(result, 127)
        self.assertIn("Claude Code CLI", stderr.getvalue())
        self.assertIn("claude -p", stderr.getvalue())

    def test_timeout_returns_distinct_failure_code(self):
        with tempfile.TemporaryDirectory() as directory:
            argv = [
                "make_film.py", "--style", "Blueprint", "--story", "A bridge", "--cwd", directory
            ]
            with mock.patch.object(sys, "argv", argv), \
                 mock.patch.object(make_film.shutil, "which", return_value="/fake/claude"), \
                 mock.patch.object(make_film.subprocess, "run", side_effect=subprocess.TimeoutExpired("claude", 3600)), \
                 contextlib.redirect_stderr(io.StringIO()):
                result = make_film.main()
        self.assertEqual(result, 124)


if __name__ == "__main__":
    unittest.main()
