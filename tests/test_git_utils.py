"""Unit tests for commit_scribe.git_utils (and the response parser).

These tests never touch the network or the real git executable: the git
wrapper is mocked, and the hook script is produced by a pure function.
"""

from __future__ import annotations

from unittest import mock

from commit_scribe.git_utils import build_hook_script, get_staged_diff
from commit_scribe.llm import _parse_response, _truncate_diff, MAX_DIFF_CHARS
from commit_scribe.demo import DEMO_MESSAGES, DEMO_PR_DESCRIPTION


def test_get_staged_diff_returns_none_outside_git_repo(tmp_path):
    """When git is unavailable / not a repo, the diff must be None."""
    with mock.patch(
        "commit_scribe.git_utils._run_git",
        return_value=(-1, "", "git executable not found"),
    ):
        assert get_staged_diff(cwd=str(tmp_path)) is None


def test_get_staged_diff_returns_none_when_nothing_staged(tmp_path):
    """An empty staged diff must yield None (not an empty string)."""
    # First call: rev-parse --show-toplevel -> valid repo root.
    # Second call: diff --cached -> empty output.
    with mock.patch(
        "commit_scribe.git_utils._run_git",
        side_effect=[
            (0, str(tmp_path) + "\n", ""),
            (0, "", ""),
        ],
    ):
        assert get_staged_diff(cwd=str(tmp_path)) is None


def test_build_hook_script_is_a_valid_shell_hook():
    """The generated hook must invoke commit-scribe and handle the msg file."""
    script = build_hook_script()

    # Must be a POSIX shell script.
    assert script.startswith("#!/bin/sh")
    # Must read the commit message file argument.
    assert "COMMIT_MSG_FILE" in script
    # Must skip merge/squash/amend sources.
    assert "COMMIT_SOURCE" in script
    # Must call the CLI in quiet mode.
    assert "commit-scribe --quiet" in script
    # Must write the generated message back to the file.
    assert ">" in script and "COMMIT_MSG_FILE" in script


def test_parse_response_extracts_messages_and_pr():
    """The parser must split commit messages and the PR description."""
    raw = (
        "===COMMIT_MESSAGES===\n"
        "1. feat(api): add new endpoint\n"
        "2. refactor(core): simplify diff parser\n"
        "3. docs: update README\n"
        "===PR_DESCRIPTION===\n"
        "## 摘要\n本次提交新增了 API 端点\n\n"
        "## 改动内容\n- 新增端点\n\n"
        "## 测试要点\n- 测试鉴权\n"
    )
    messages, pr = _parse_response(raw)

    assert messages == [
        "feat(api): add new endpoint",
        "refactor(core): simplify diff parser",
        "docs: update README",
    ]
    assert "## 摘要" in pr
    assert "## 改动内容" in pr
    assert "## 测试要点" in pr


# --- Tests for diff truncation ---

def test_truncate_diff_keeps_short_diffs_unchanged():
    """Diffs under MAX_DIFF_CHARS must be returned as-is."""
    short = "a" * 100
    assert _truncate_diff(short) == short


def test_truncate_diff_cuts_long_diffs_with_note():
    """Diffs over MAX_DIFF_CHARS must be truncated and include a note."""
    long_diff = "x" * (MAX_DIFF_CHARS + 500)
    result = _truncate_diff(long_diff)
    assert len(result) < len(long_diff)
    assert "truncated" in result
    # Must still start and end with original content.
    assert result.startswith("x")
    assert result.endswith("x")


# --- Tests for demo mode data ---

def test_demo_messages_are_valid_conventional_commits():
    """Each demo message must match the Conventional Commits pattern."""
    import re
    pattern = re.compile(
        r"^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)"
        r"(?:\([^)]+\))?!?:\s+.+$"
    )
    for msg in DEMO_MESSAGES:
        assert pattern.match(msg), f"Invalid commit message: {msg}"


def test_demo_pr_description_has_all_sections():
    """The demo PR description must contain all three required sections."""
    assert "## 摘要" in DEMO_PR_DESCRIPTION
    assert "## 改动内容" in DEMO_PR_DESCRIPTION
    assert "## 测试要点" in DEMO_PR_DESCRIPTION


# --- Tests for parser edge cases ---

def test_parse_response_handles_missing_markers():
    """When markers are absent, parser must still return something sane."""
    raw = "feat(x): did something\nrandom text"
    messages, pr = _parse_response(raw)
    assert isinstance(messages, list)
    assert isinstance(pr, str)
