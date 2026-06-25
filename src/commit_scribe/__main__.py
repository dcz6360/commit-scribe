"""Enable `python -m commit_scribe` invocation."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
