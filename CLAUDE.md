# CLAUDE.md

This file guides Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

Learning project: using the Anthropic Python SDK. The code lives in the `src/python_claude`
package; runnable entry points are in `src/python_claude/examples/`.

## Common commands

- Activate the virtualenv (Python 3.14, Windows):
  - PowerShell: `.venv\Scripts\Activate.ps1`
  - Git Bash: `source .venv/Scripts/activate`
- Install (editable, with dev tools): `.venv/Scripts/pip install -e ".[dev]"`
- Run tests: `.venv/Scripts/pytest`
- Lint / format: `.venv/Scripts/ruff check .` and `.venv/Scripts/ruff format .`
- Run an example: `.venv/Scripts/python -m python_claude.examples.<name>`

## Environment

- `ANTHROPIC_API_KEY` (and optionally `VOYAGE_API_KEY`, `AGENT_ID`, `ENVIRONMENT_ID`) are loaded
  from the `.env` file by `python_claude.config`. `.env` and `.venv` are in `.gitignore`.

## Architecture

- `config.py` holds paths, the default model and a lazily created shared Anthropic client.
- Modules do no work at import time; functions that call an API take `client=None` and fall
  back to `config.get_client()`, so tests can inject a fake client.
- Tests in `tests/` are fully mocked and never call the network.

## Code conventions

- File order: standard library imports → third-party imports → project imports → constants →
  classes/functions → `__main__` block. Each part has a header comment.
- Type hints, Google-style docstrings, line length 100 (ruff).

## Assistant guidelines

- Write code in English, including comments.
- Answer the user in Vietnamese.
