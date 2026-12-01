---
name: refactor-src-layout
description: Refactor a Python learning project into a standard src/ package layout with PEP 8, type hints, English-only code/docs, no import-time side effects, bug fixes, and a fully mocked pytest suite. Use when the user asks to refactor, standardize, or run/continue the src-layout refactor plan.
---

# Refactor to a standard `src/` layout

Project-specific details (target tree, old → new file mapping, known bugs,
per-module API notes, test list) live in
[references/module-map.md](references/module-map.md). Read it before starting.

## Decisions (fixed, do not re-ask)

- Use the `src/<package>/` layout (package name for this repo: `python_claude`).
- Translate code, comments, docstrings, print messages, prompts, README and
  CLAUDE.md to English. CLAUDE.md keeps the rule "answer the user in
  Vietnamese", written in English.
- Keep data files unchanged (e.g. `hanoi_real_estate.md`, `midle.txt`); only
  move them to `data/`.
- Never commit unless the user asks.

## Workflow

1. **Survey.** Read every `.py`, notebook and README. List bugs, duplication,
   import-time side effects and hardcoded IDs/model names. Compare with the
   "Known bugs" list in the module map and add anything new.
2. **Tooling.** Add `pyproject.toml`:
   - `requires-python = ">=3.14"`, runtime deps (`anthropic`, `python-dotenv`,
     `pydantic`, `voyageai`).
   - `[project.optional-dependencies] dev = ["pytest", "ruff"]`.
   - `[tool.pytest.ini_options] testpaths = ["tests"]`.
   - `[tool.ruff]` line-length 100, lint rules `E, F, I, UP, B`.
   - Update `.gitignore`: `.pytest_cache/`, `.ruff_cache/`, `*.egg-info/`.
3. **Core.** Create `src/<package>/` with:
   - `config.py`: `PROJECT_ROOT`, `DATA_DIR`, `DEFAULT_MODEL`,
     `DEFAULT_MAX_TOKENS`, lazy `get_client()` (calls `load_dotenv()` once),
     `require_env(name)`.
   - `messages.py`: `extract_text(message) -> str`.
4. **Move modules** one by one following the mapping table, applying the
   refactor rules below. Move data to `data/`, notebooks to `notebooks/`
   (update their imports). Delete the old directories afterwards; most files
   are untracked, so use plain moves rather than `git mv`.
5. **Tests.** Write one test file per module following the test rules. Run
   `pytest` until green.
6. **Docs.** Rewrite README (structure, setup, usage, running tests) and
   CLAUDE.md (install, test and lint commands).
7. **Verify** with the checklist below and report results honestly, including
   any failures.

## Refactor rules

- Keep the CLAUDE.md file order, each part with a header comment: stdlib
  imports → third-party imports → project imports → constants →
  classes/functions → `__main__` block.
- No work at import time: no `load_dotenv()`, client creation, file reads or
  global mutable state at module level.
- Functions that call an API take `client=None` and fall back to
  `config.get_client()`; tests pass a fake client.
- Use `config` constants instead of hardcoded model names and `max_tokens`.
- Type hints with built-in generics (`list[str]`, `dict[str, Any]`),
  Google-style docstrings, f-strings, `pathlib`, `with open(...)`.
- Remove unused imports, fix typos, use snake_case names.
- IDs and secrets come from environment variables via `require_env`.
- Prefer pure helpers (take text/data, return values) separated from I/O and
  interactive `input()` loops; interactive code lives in `examples/`.

## Test rules

- pytest only; no network calls and no real API keys.
- `tests/conftest.py` provides fake message/block builders
  (`types.SimpleNamespace`), a `MagicMock` client fixture, and an autouse
  fixture that sets a dummy `ANTHROPIC_API_KEY`.
- Use `tmp_path` for any file I/O.
- Cover happy paths, edge cases and error paths (invalid input, unknown tool,
  dimension mismatch, path escape, ...).
- Test pure helpers directly; test API-calling functions with the fake client
  and assert on the parameters passed to it.

## Verification checklist

1. `.venv/Scripts/pip install -e ".[dev]"`
2. `.venv/Scripts/ruff check .` and `.venv/Scripts/ruff format --check .`
3. `.venv/Scripts/pytest -v` — all green; show the output.
4. Import smoke test of every module without API keys (proves no import-time
   side effects).
5. Grep for Vietnamese diacritics in `src/`, `tests/`, README and CLAUDE.md —
   expect none except the data files.
6. Optional live API call (e.g. `python -m python_claude.examples.tool_chat`)
   only with the user's consent, since it costs credits.
