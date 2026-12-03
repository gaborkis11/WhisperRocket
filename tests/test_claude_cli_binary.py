#!/usr/bin/env python3
"""
Tests for finding the claude binary past a mise shim (claude_cli.py).

On Omarchy `claude` is a mise shim with auto_update = "4h": the shim installs a
new release before it runs the command, and the first cleanup of the morning
timed out waiting for that download (2026-12-03). find_binary() therefore asks
`mise which claude` for the real binary, and falls back to the shim whenever
that answer is missing, wrong or slow.

Standard library only. Uses small shell scripts in place of mise and claude.

    python3 tests/test_claude_cli_binary.py
"""
import os
import stat
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

import claude_cli  # noqa: E402

passed = 0
failed = 0


def check(name, condition, detail=""):
    global passed, failed
    if condition:
        passed += 1
        print(f"  PASS  {name}")
    else:
        failed += 1
        print(f"  FAIL  {name}  {detail}")


def executable(path: Path, body: str) -> Path:
    path.write_text("#!/bin/sh\n" + body + "\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return path


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    real = executable(root / "real-claude", "echo real")
    (root / "bin").mkdir()
    (root / "shims").mkdir()

    def shim_for(mise_body: str) -> str:
        """A fresh `mise` with this body, and a `claude` shim linking to it"""
        mise = executable(root / "bin" / "mise", mise_body)
        shim = root / "shims" / "claude"
        if shim.is_symlink():
            shim.unlink()
        shim.symlink_to(mise)
        return str(shim)

    shim = shim_for(f'[ "$1 $2" = "which claude" ] && echo "{real}" && exit 0\nexit 1')
    check("a mise shim resolves to the real binary",
          claude_cli._past_mise_shim(shim) == str(real), claude_cli._past_mise_shim(shim))

    plain = executable(root / "claude", "echo plain")
    check("a binary that is not a shim is returned unchanged",
          claude_cli._past_mise_shim(str(plain)) == str(plain))

    shim = shim_for("exit 1")
    check("mise failing falls back to the shim", claude_cli._past_mise_shim(shim) == shim)

    shim = shim_for(f'echo "{root}/missing"')
    check("a path that does not exist falls back to the shim",
          claude_cli._past_mise_shim(shim) == shim)

    shim = shim_for("echo")
    check("an empty answer falls back to the shim", claude_cli._past_mise_shim(shim) == shim)

    shim = shim_for("sleep 5")
    saved = claude_cli._MISE_WHICH_TIMEOUT
    claude_cli._MISE_WHICH_TIMEOUT = 1
    check("a slow mise falls back to the shim", claude_cli._past_mise_shim(shim) == shim)
    claude_cli._MISE_WHICH_TIMEOUT = saved

    shim = shim_for(f'echo "{real}"')
    saved_path = os.environ.get("PATH", "")
    os.environ["PATH"] = str(root / "shims")
    try:
        found = claude_cli.find_binary()
    finally:
        os.environ["PATH"] = saved_path
    check("find_binary() goes past the shim on PATH", found == str(real), str(found))

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
