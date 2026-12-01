# python-claude

A learning project for exploring the [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python).

## Features

- **Chatbot**: multi-turn terminal chat with a system prompt and streaming responses.
- **Tool use**: date/time tools, the text editor tool and server-side web search with citations.
- **Prompt evaluation**: generates a test dataset with Claude, runs a prompt on each test case,
  then grades the output by model and by code (Python / JSON / regex syntax validation).
- **RAG**: section chunking, Voyage AI embeddings and an in-memory vector index.
- **Structured extraction** with Pydantic models, **Message Batches**, **adaptive thinking**,
  **Managed Agents** and a **lost-in-the-middle** experiment.

## Project structure

```
.
├── data/                          # Datasets and documents used by the examples
├── notebooks/                     # Scratch notebooks
├── src/python_claude/
│   ├── config.py                  # Paths, default model, lazy Anthropic client, env helpers
│   ├── messages.py                # extract_text() helper
│   ├── chat/session.py            # ChatSession (history, system prompt, chat, stream)
│   ├── tools/                     # datetime_tools, text_editor, web_search
│   ├── evaluation/prompt_eval.py  # Dataset generation, running and grading test cases
│   ├── rag/                       # chunking, embeddings, vector_index, pipeline
│   ├── extraction.py              # Pydantic-based data extraction
│   ├── batch.py                   # Message Batches API
│   ├── thinking.py                # Adaptive thinking
│   ├── managed_agent.py           # Claude Managed Agents chat
│   ├── experiments/               # lost_in_the_middle
│   └── examples/                  # Runnable entry points
├── tests/                         # pytest suite (fully mocked, no API calls)
└── pyproject.toml
```

## Setup

Requires Python 3.14.

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/Scripts/activate   # Git Bash
   .venv\Scripts\Activate.ps1      # PowerShell
   ```

2. Install the package in editable mode with the dev tools:

   ```bash
   pip install -e ".[dev]"
   ```

3. Create a `.env` file in the project root:

   ```
   ANTHROPIC_API_KEY=your-api-key
   VOYAGE_API_KEY=your-voyage-key      # only for the RAG example
   AGENT_ID=agent_...                  # only for the managed agent example
   ENVIRONMENT_ID=env_...              # only for the managed agent example
   ```

## Usage

```bash
python -m python_claude.examples.chatbot
python -m python_claude.examples.tool_chat
python -m python_claude.examples.prompt_eval            # add --generate for a new dataset
python -m python_claude.examples.rag
python -m python_claude.examples.text_editor_agent
python -m python_claude.examples.web_search
python -m python_claude.examples.batch
python -m python_claude.examples.thinking
python -m python_claude.examples.managed_agent
python -m python_claude.examples.lost_in_the_middle
```

## Development

```bash
pytest              # run the tests (no API key or network needed)
ruff check .        # lint
ruff format .       # format
```
