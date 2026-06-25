# commit-scribe

> An intelligent Commit and Pull Request description generator that reads staged Git diffs, calls an OpenAI-compatible LLM, and produces Conventional Commits messages plus a complete PR description.

[中文](./README.md) | [OpenAI Codex OSS Application Notes](./OPENAI_CODEX_OSS_APPLICATION.md)

![Python](https://img.shields.io/badge/python-3.9+-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Version](https://img.shields.io/badge/version-0.1.0-orange)
![CI](https://github.com/dcz6360/commit-scribe/actions/workflows/ci.yml/badge.svg)

`commit-scribe` is a lightweight Git helper CLI. It reads the staged diff in the current repository, sends it to an OpenAI-compatible large language model, and automatically generates:

- **3 candidate commit messages** that follow the [Conventional Commits](https://www.conventionalcommits.org/) specification;
- a **complete Pull Request description** in Markdown, including Summary, Changes, and Test Notes sections.

The preferred commit message is copied to the clipboard automatically. The tool can also install itself as a `prepare-commit-msg` hook so every `git commit` can be assisted by generated commit text.

---

## Features

- Captures staged changes with `git diff --cached`
- Generates Conventional Commits messages in the `type(scope): subject` format
- Generates a structured Pull Request description in Markdown
- Installs and uninstalls a `prepare-commit-msg` Git hook
- Uses `rich` for readable terminal output
- Copies the preferred message to the clipboard with graceful fallback when clipboard access is unavailable
- Calls OpenAI-compatible APIs through `requests`; no `openai` SDK required
- Handles empty diffs, missing API keys, authentication failures, and network errors with user-friendly messages

---

## Installation

### Install from source

```bash
git clone https://github.com/dcz6360/commit-scribe.git
cd commit-scribe
pip install -e .
```

### Install with pipx

```bash
pipx install git+https://github.com/dcz6360/commit-scribe.git
```

### Install runtime dependencies only

```bash
pip install -r requirements.txt
```

---

## Configuration

`commit-scribe` is configured through environment variables:

| Environment variable | Required | Default | Description |
| --- | --- | --- | --- |
| `COMMIT_SCRIBE_API_KEY` | Yes | — | API key for an OpenAI-compatible endpoint |
| `COMMIT_SCRIBE_BASE_URL` | No | `https://api.openai.com/v1` | OpenAI-compatible API base URL, such as OpenAI, Azure, local vLLM, or ollama-compatible services |
| `COMMIT_SCRIBE_MODEL` | No | `gpt-4o-mini` | Default model name |

### Examples

**Linux / macOS:**

```bash
export COMMIT_SCRIBE_API_KEY=sk-xxxxxxxxxxxx
export COMMIT_SCRIBE_BASE_URL=https://api.openai.com/v1
export COMMIT_SCRIBE_MODEL=gpt-4o-mini
```

**Windows CMD:**

```cmd
set COMMIT_SCRIBE_API_KEY=sk-xxxxxxxxxxxx
set COMMIT_SCRIBE_BASE_URL=https://api.openai.com/v1
set COMMIT_SCRIBE_MODEL=gpt-4o-mini
```

**PowerShell:**

```powershell
$env:COMMIT_SCRIBE_API_KEY='sk-xxxxxxxxxxxx'
$env:COMMIT_SCRIBE_BASE_URL='https://api.openai.com/v1'
$env:COMMIT_SCRIBE_MODEL='gpt-4o-mini'
```

You can also copy `.env.example` to `.env` and fill in real values. The project does not load `.env` automatically, so use a tool such as `direnv` or load the file from your shell.

---

## Usage

### Try the demo without an API key

```bash
commit-scribe --demo
```

The built-in demo diff immediately shows generated commit messages and a Pull Request description without any configuration:

```text
Candidate Commit Messages
  1. fix(auth): replace plaintext password comparison with bcrypt verification
  2. feat(auth): add login event logging with IP address tracking
  3. refactor(auth): extract verify_password helper for password validation

Pull Request Description
  ## Summary
  This change fixes a security issue in the authentication module...
  ## Changes
  - src/auth/login.py: replaces plaintext password comparison with bcrypt verification...
  ## Test Notes
  - Verify that users can log in with the correct password...
```

### Generate commit messages and a PR description

```bash
git add .
commit-scribe
```

The command prints 3 candidate messages and a PR description with `rich`, then copies the preferred message to the clipboard.

### Output only the PR description

```bash
commit-scribe --pr > pr_description.md
```

### Use a specific model

```bash
commit-scribe --model gpt-4o
```

### Disable clipboard copy

```bash
commit-scribe --no-copy
```

### Show help

```bash
commit-scribe --help
```

---

## Git Hook

### Install the hook

Run this command from any Git repository root:

```bash
commit-scribe --install-hook
```

The command writes a `prepare-commit-msg` hook under `.git/hooks/`. On POSIX systems it marks the hook as executable; on Windows it writes an additional compatible script. After installation, `git commit` automatically invokes `commit-scribe` and fills the commit message editor.

### Uninstall the hook

```bash
commit-scribe --uninstall-hook
```

> The hook skips merge, squash, amend, and similar scenarios to avoid overwriting existing messages.

---

## Supported Models

Any model that exposes an OpenAI-compatible Chat Completions API (`POST /v1/chat/completions`) can be used, for example:

- OpenAI: `gpt-4o`, `gpt-4o-mini`, `gpt-4-turbo`
- DeepSeek: `deepseek-chat` with `COMMIT_SCRIBE_BASE_URL`
- Local deployments: compatible endpoints from `ollama`, `vLLM`, `LM Studio`, and similar tools

---

## Privacy

`commit-scribe` sends only the current repository's **staged diff text** to the configured LLM endpoint. It does not upload repository metadata, commit history, or unrelated file contents. Make sure your chosen API provider meets your data compliance requirements. For sensitive repositories, consider using a privately deployed model endpoint.

---

## Project Structure

```text
commit-scribe/
├── src/commit_scribe/
│   ├── __init__.py        # Version
│   ├── __main__.py        # Supports python -m commit_scribe
│   ├── cli.py             # argparse entry point
│   ├── git_utils.py       # Git diff and hook management
│   ├── llm.py             # LLM API call and response parsing
│   └── prompts.py         # Prompt templates
├── tests/
│   └── test_git_utils.py  # Unit tests
├── pyproject.toml
├── requirements.txt
├── .env.example
├── README.en.md
├── OPENAI_CODEX_OSS_APPLICATION.md
├── LICENSE
└── README.md
```

---

## Development

```bash
pip install -e ".[dev]"
python -m pytest tests/ -q
```

---

## License

[MIT](./LICENSE) © 2026 commit-scribe contributors
