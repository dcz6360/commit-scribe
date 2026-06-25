"""LLM interaction: build prompt, call chat completions, parse response."""

from __future__ import annotations

import os
import re
from typing import Dict, List, Optional, Tuple

import requests

from .prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE

DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-4o-mini"

# Maximum diff size (in characters) sent to the LLM to avoid exceeding
# context windows. Larger diffs are truncated with a trailing note.
MAX_DIFF_CHARS = 8000

# Delimiters used to split the model output into sections.
_COMMIT_MARKER = "===COMMIT_MESSAGES==="
_PR_MARKER = "===PR_DESCRIPTION==="

# Matches a Conventional Commit message: `type(scope)!: subject`.
_COMMIT_RE = re.compile(
    r"(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)"
    r"(?:\([^)]+\))?!?:\s+.+$",
    re.MULTILINE,
)


class LLMError(Exception):
    """Raised when the LLM call or response parsing fails."""


def get_api_key() -> Optional[str]:
    """Return the configured API key, or None when not set."""
    value = os.environ.get("COMMIT_SCRIBE_API_KEY")
    return value or None


def get_base_url() -> str:
    """Return the configured base URL (defaults to OpenAI)."""
    return os.environ.get("COMMIT_SCRIBE_BASE_URL") or DEFAULT_BASE_URL


def get_default_model() -> str:
    """Return the configured default model."""
    return os.environ.get("COMMIT_SCRIBE_MODEL") or DEFAULT_MODEL


def _truncate_diff(diff: str) -> str:
    """Truncate a diff to MAX_DIFF_CHARS, appending a note when cut."""
    if len(diff) <= MAX_DIFF_CHARS:
        return diff
    half = MAX_DIFF_CHARS // 2
    return (
        diff[:half]
        + "\n\n... [diff truncated: "
        f"{len(diff) - MAX_DIFF_CHARS} chars omitted] ...\n\n"
        + diff[-half:]
    )


def _build_messages(diff: str) -> List[Dict[str, str]]:
    """Build the chat messages payload."""
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": USER_PROMPT_TEMPLATE.format(diff=diff)},
    ]


def _call_llm(diff: str, model: str) -> str:
    """Call the chat completions endpoint and return raw text content.

    Raises :class:`LLMError` on network, auth, or HTTP errors.
    """
    api_key = get_api_key()
    if not api_key:
        raise LLMError("missing_api_key")
    url = get_base_url().rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "messages": _build_messages(diff),
        "temperature": 0.4,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=60)
    except requests.RequestException as exc:
        raise LLMError(f"network error: {exc}") from exc
    if resp.status_code == 401:
        raise LLMError("auth_failed")
    if resp.status_code >= 400:
        raise LLMError(f"http {resp.status_code}: {resp.text[:200]}")
    try:
        data = resp.json()
    except ValueError as exc:
        raise LLMError(f"invalid json response: {exc}") from exc
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as exc:
        raise LLMError(f"unexpected response shape: {exc}") from exc


def _parse_response(text: str) -> Tuple[List[str], str]:
    """Parse raw model text into (commit_messages, pr_description)."""
    # Split off the PR description first, then the commit section.
    if _PR_MARKER in text:
        commit_part, pr_part = text.split(_PR_MARKER, 1)
    else:
        commit_part, pr_part = text, ""
    if _COMMIT_MARKER in commit_part:
        _, commit_part = commit_part.split(_COMMIT_MARKER, 1)

    messages = [m.group(0).strip() for m in _COMMIT_RE.finditer(commit_part)]
    # Keep at most 3 messages (best-ranked).
    messages = messages[:3]
    pr_description = pr_part.strip()
    return messages, pr_description


def generate_commit_messages(
    diff: str, model: Optional[str] = None
) -> Tuple[List[str], str]:
    """Generate commit messages and a PR description from a diff.

    Returns ``(messages, pr_description)``. Raises :class:`LLMError` on failure.
    """
    model = model or get_default_model()
    raw = _call_llm(_truncate_diff(diff), model)
    return _parse_response(raw)
