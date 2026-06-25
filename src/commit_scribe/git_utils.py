"""Git helper utilities: read the staged diff and manage commit hooks."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import List, Optional, Tuple


def _run_git(
    args: List[str], cwd: Optional[str] = None
) -> Tuple[int, str, str]:
    """Run a git command, returning (returncode, stdout, stderr).

    Returns (-1, "", err) when the git executable cannot be found.
    """
    try:
        completed = subprocess.run(
            ["git", *args],
            capture_output=True,
            text=True,
            cwd=cwd,
            check=False,
        )
        return completed.returncode, completed.stdout, completed.stderr
    except FileNotFoundError:
        return -1, "", "git executable not found"


def get_repo_root(cwd: Optional[str] = None) -> Optional[Path]:
    """Return the repository root directory, or None if not in a git repo."""
    code, out, _ = _run_git(["rev-parse", "--show-toplevel"], cwd=cwd)
    if code != 0 or not out.strip():
        return None
    return Path(out.strip())


def get_staged_diff(cwd: Optional[str] = None) -> Optional[str]:
    """Return the staged diff as a string.

    Returns None when not inside a git repository or when nothing is staged.
    """
    root = get_repo_root(cwd=cwd)
    if root is None:
        return None
    code, out, _ = _run_git(
        ["diff", "--cached", "--no-color"], cwd=str(root)
    )
    if code != 0:
        return None
    diff = out.strip()
    if not diff:
        return None
    return diff


def build_hook_script() -> str:
    """Return the content of a prepare-commit-msg hook.

    Pure function kept separate from :func:`install_hook` so it can be unit
    tested without touching the filesystem. The script invokes
    ``commit-scribe --quiet`` to obtain a single best-guess message.
    """
    return """\
#!/bin/sh
# commit-scribe prepare-commit-msg hook
# Automatically generates a Conventional Commit message from staged changes.
# Installed by `commit-scribe --install-hook`.

COMMIT_MSG_FILE=$1
COMMIT_SOURCE=$2

# Skip generation for merge / squash / amend / template commits.
if [ -n "$COMMIT_SOURCE" ]; then
    exit 0
fi

# Generate the message; stdout holds the message, diagnostics go to stderr.
GENERATED=$(commit-scribe --quiet 2>/dev/null)
if [ -n "$GENERATED" ]; then
    printf '%s\\n' "$GENERATED" > "$COMMIT_MSG_FILE"
fi
"""


def _build_windows_shim() -> str:
    """Return a Windows-compatible .bat shim for the hook."""
    return (
        "@echo off\r\n"
        "REM commit-scribe prepare-commit-msg hook (Windows compatibility shim)\r\n"
        "REM Git for Windows runs the sh hook via bash; this shim is a fallback.\r\n"
        "where sh >nul 2>nul && sh \"%~dp0prepare-commit-msg\" %*\r\n"
    )


def install_hook(cwd: Optional[str] = None) -> Path:
    """Install the prepare-commit-msg hook and return its path."""
    root = get_repo_root(cwd=cwd)
    if root is None:
        raise RuntimeError("not inside a git repository")
    hooks_dir = root / ".git" / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    hook_path = hooks_dir / "prepare-commit-msg"
    hook_path.write_text(build_hook_script(), encoding="utf-8")
    # Best-effort chmod on POSIX; harmless on Windows.
    try:
        os.chmod(hook_path, 0o755)
    except OSError:
        pass
    # Windows compatibility shim (no-op on POSIX).
    (hooks_dir / "prepare-commit-msg.bat").write_text(
        _build_windows_shim(), encoding="utf-8"
    )
    return hook_path


def uninstall_hook(cwd: Optional[str] = None) -> bool:
    """Remove the prepare-commit-msg hook. Returns True if something removed."""
    root = get_repo_root(cwd=cwd)
    if root is None:
        raise RuntimeError("not inside a git repository")
    hooks_dir = root / ".git" / "hooks"
    removed = False
    for name in ("prepare-commit-msg", "prepare-commit-msg.bat"):
        path = hooks_dir / name
        if path.exists():
            path.unlink()
            removed = True
    return removed
