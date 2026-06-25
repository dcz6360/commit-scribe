# Contributing to commit-scribe

Thanks for your interest in contributing! This guide covers the basics.

## Development setup

```bash
git clone https://github.com/dcz6360/commit-scribe.git
cd commit-scribe
pip install -e ".[dev]"
```

## Running tests

```bash
python -m pytest tests/ -v
```

## Code style

- Python 3.9+ compatible
- Type annotations on all public functions
- Keep files under 200 lines — split modules when they grow
- Comments in English; CLI help text in Chinese
- Follow existing import ordering (stdlib → third-party → local)

## Submitting changes

1. Fork the repo and create a feature branch from `main`
2. Write tests for any new functionality
3. Ensure `pytest` passes locally
4. Open a PR with a clear description of what and why

## Reporting bugs

Open a GitHub Issue with:
- OS and Python version
- Steps to reproduce
- Expected vs actual behavior
- Relevant logs (redact any API keys)
