# python-claude

A learning project for exploring the [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python).

## Features

- **Chatbot**: a multi-turn chat session in the terminal with a system prompt and streaming responses.
- **Prompt evaluation**: generates a test dataset with Claude, runs a prompt against each test case, then grades the output both by model and by code (Python / JSON / regex syntax validation).

## Project structure

```
.
├── implement/              # Entry points
│   ├── chatbot_impl.py     # Run the terminal chatbot
│   └── prompt_eval_impl.py # Run the prompt evaluation
├── services/               # Core logic
│   ├── chatbot.py          # ChatSession class (messages, system prompt, chat, stream)
│   ├── prompt_eval.py      # Dataset generation, running and grading test cases
│   ├── prompting.py        # PromptEvaluator class
│   └── tools.py            # (work in progress)
└── dataset.json            # Generated test cases
```

## Setup

Requires Python 3.14.

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/Scripts/activate   # Git Bash
   .venv\Scripts\Activate.ps1      # PowerShell
   ```

2. Install dependencies:

   ```bash
   pip install anthropic python-dotenv
   ```

3. Create a `.env` file in the project root with your API key:

   ```
   ANTHROPIC_API_KEY=your-api-key
   ```

## Usage

Run from the project root as modules so that `services` can be imported:

```bash
python -m implement.chatbot_impl
python -m implement.prompt_eval_impl
```
