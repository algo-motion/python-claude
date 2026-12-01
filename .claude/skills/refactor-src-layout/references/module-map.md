# python-claude module map

## Target layout

```
pyproject.toml
README.md / CLAUDE.md
data/            dataset.json, hanoi_real_estate.md, user_profile.md, midle.txt
notebooks/       extraction.ipynb (from test.ipynb), chunking.ipynb (from implement/test.ipynb)
src/python_claude/
  __init__.py
  config.py
  messages.py
  chat/session.py
  tools/datetime_tools.py
  tools/text_editor.py
  tools/web_search.py
  evaluation/prompt_eval.py
  rag/chunking.py
  rag/embeddings.py
  rag/vector_index.py
  rag/pipeline.py
  extraction.py
  batch.py
  thinking.py
  managed_agent.py
  experiments/lost_in_the_middle.py
  examples/        chatbot.py, tool_chat.py, prompt_eval.py, rag.py, text_editor_agent.py,
                   web_search.py, batch.py, thinking.py, managed_agent.py, lost_in_the_middle.py
tests/
  conftest.py + one test file per module
```

Run examples with `python -m python_claude.examples.<name>`.

## Old → new mapping

| Old file | New location |
|---|---|
| `services/chatbot.py` | `chat/session.py` |
| `services/tools.py` | `tools/datetime_tools.py` |
| `current_date.py` | removed (duplicates `datetime_tools`) |
| `services/text_editor.py` | `tools/text_editor.py` + `examples/text_editor_agent.py` |
| `services/websearch.py` | `tools/web_search.py` + `examples/web_search.py` |
| `services/prompt_eval.py` | `evaluation/prompt_eval.py` |
| `services/prompting.py` | merged into `evaluation/prompt_eval.py` (`PromptEvaluator` stub) |
| `services/doc_chunk.py` | `rag/chunking.py` + `rag/embeddings.py` |
| `services/vectordb.py` | `rag/vector_index.py` |
| `implement/rag_impl.py` | `rag/pipeline.py` + `examples/rag.py` |
| `services/extract_agent.py` | `extraction.py` |
| `services/batch_api.py` | `batch.py` + `examples/batch.py` |
| `services/thinking.py` | `thinking.py` + `examples/thinking.py` |
| `services/chat_agent.py` | `managed_agent.py` + `examples/managed_agent.py` |
| `services/lostinmidle_test.py` | `experiments/lost_in_the_middle.py` (old name matches pytest's `*_test.py`) |
| `implement/chatbot_impl.py` | `examples/chatbot.py` + `examples/tool_chat.py` |
| `implement/prompt_eval_impl.py` | `examples/prompt_eval.py` |

## Known bugs to fix

- `ChatSession.set_system_prompt` was removed but is still called
  (`services/prompt_eval.py`, `implement/chatbot_impl.py`).
- `prompt_eval` calls `json.loads(session.chat())`, but `chat()` returns a
  `Message`, not text.
- `ChatSession.chat()` writes `tools`/`system` into the shared `self.param`, so
  they leak into later calls.
- `grade_by_code` returns `None` for an unknown format → crash in
  `(model_score + code_score) / 2`.
- Text editor agent: a tool exception crashes the loop (should become an
  `is_error=True` result); `messages.create` block is duplicated.
- RAG: document chunks are embedded with `input_type="query"` (should be
  `"document"`); the module-level `VectorIndex` re-adds all chunks on every
  search.
- `doc_chunk.py`, `text_editor.py`, `batch_api.py`, `thinking.py`,
  `websearch.py` create clients at import time.
- `chat_agent.py`: hardcoded agent/environment IDs; `main()` is commented out.
- `lostinmidle_test.py`: file opened without closing.
- Typos: `anwser`, `promt02`, `run_conversion`.
- Unused imports (`json`, `services.tools` in `chatbot.py`; duplicates in
  `chatbot_impl.py`; `json`, `tools` in `thinking.py`).

## Per-module API notes

- **`config.py`**: `PROJECT_ROOT = Path(__file__).resolve().parents[2]`,
  `DATA_DIR`, `DEFAULT_MODEL = "claude-sonnet-5-5"`, `DEFAULT_MAX_TOKENS`,
  `get_client()` (cached), `require_env(name)` (raises with a clear message).
- **`chat/session.py`**: `ChatSession(model=..., max_tokens=..., system=None, client=None)`;
  `add_message(role, content)`; `set_system_prompt(text | None)` (empty/None
  clears it); private `_build_params(tools=None)` builds a fresh dict per call;
  `chat(tools=None) -> Message`; `chat_text() -> str`; `stream() -> str` via
  `client.messages.stream(...).text_stream`. Let `AuthenticationError`
  propagate; examples print a friendly message.
- **`tools/datetime_tools.py`**: `DATETIME_FORMAT`, `get_current_datetime`,
  `add_duration_to_datetime`, schemas, `TOOL_FUNCTIONS` registry,
  `TOOL_SCHEMAS`, `run_tool` (raises `ValueError` for unknown names),
  `run_tools(message)` (errors → `is_error=True`).
- **`tools/text_editor.py`**: `TextEditor(base_dir)` with `_resolve_path`
  (rejects paths outside `base_dir`) and `handle(tool_input) -> str`
  (`view`, `str_replace`, `create`, `insert`); `run_editor_agent(question,
  messages, editor, client=None)` with a single `_create()` helper.
- **`tools/web_search.py`**: `ask_with_web_search(question, allowed_domains, client=None)`;
  pure `format_citations(content) -> tuple[str, list[str]]`.
- **`evaluation/prompt_eval.py`**: `generate_dataset`, `run_prompt`,
  `grade_by_model`, `grade_by_code`, `validate_python/json/regex`,
  `_parse_json` (strips ```json fences), `run_test_case`, `run_eval` — all take
  `client=None`. Default dataset path `DATA_DIR / "dataset.json"`.
- **`rag/chunking.py`**: `load_text(path)`, pure `chunk_by_size(text, chunk_size, overlap_size)`,
  `chunk_by_section(text)`.
- **`rag/embeddings.py`**: `generate_embeddings(texts, input_type="document", model=..., client=None)`
  with a lazy voyage client.
- **`rag/vector_index.py`**: `VectorIndex` unchanged in behavior; modern typing.
- **`rag/pipeline.py`**: `build_index(text, embed_fn) -> VectorIndex`,
  `search(index, question, embed_fn, k=2)`.
- **`extraction.py`**: `Address`, `User` models; `extract_user(file_path, client=None) -> User`.
- **`batch.py`**: `create_batch(prompts: dict[str, str], client=None) -> str`,
  `wait_for_batch(batch_id, poll_seconds=60, client=None)`,
  `collect_results(results) -> dict[str, str]`.
- **`thinking.py`**: `chat_with_thinking(messages, effort="medium", client=None)`.
- **`managed_agent.py`**: IDs from `AGENT_ID` / `ENVIRONMENT_ID` env vars;
  `run_chat(client=None)`.
- **`experiments/lost_in_the_middle.py`**: `run_trials(prompt, expected, trials=3, client=None)`.

## Test files and key cases

- `test_messages.py`: mixed text/tool blocks, no text blocks.
- `test_session.py`: params built correctly; system prompt set and cleared;
  tools do not leak between calls; `chat_text`; `stream` accumulates text.
- `test_datetime_tools.py`: default/custom/empty format; add
  positive/negative/fractional days; invalid date string; unknown tool;
  `run_tools` success and error blocks.
- `test_text_editor.py`: view file/dir/range; `str_replace` with 0/1/many
  matches; create nested file; insert at 0 and in the middle; path escape
  rejected; unknown command; agent loop with one tool round-trip.
- `test_prompt_eval.py`: validators valid/invalid; unknown format;
  `_parse_json` with fences; `run_eval` with scripted fake client.
- `test_chunking.py`: exact multiple, last partial chunk, overlap ≥ size,
  negative overlap, size ≤ 0, section split.
- `test_vector_index.py`: cosine and euclidean search order, dimension
  mismatch, `k <= 0`, empty index, embedding function path, zero vectors.
- `test_rag_pipeline.py`: deterministic fake `embed_fn`.
- `test_web_search.py`: `format_citations` numbering and de-duplication.
- `test_batch.py`: `collect_results` with succeeded/errored/expired items.
- `test_extraction.py`: fake `messages.parse` returning a `User`.
