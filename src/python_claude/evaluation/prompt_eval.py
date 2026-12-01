"""Prompt evaluation: generate a dataset, run a prompt on it and grade the output."""

# Standard library imports
import ast
import json
import re
from pathlib import Path
from statistics import mean
from typing import Any

# Third-party imports
import anthropic

# Project imports
from python_claude.chat.session import USER_ROLE, ChatSession
from python_claude.config import DATA_DIR

# Constants
DATASET_PATH = DATA_DIR / "dataset.json"
MAX_SCORE = 10
JSON_ONLY_SYSTEM_PROMPT = (
    "Only return the result in JSON format and do not include any other descriptive text."
)
DATASET_PROMPT = """
Generate an evaluation dataset for a prompt evaluation. The dataset will be used to evaluate
prompts that generate Python, JSON, or Regex specifically for AWS-related tasks. Generate an
array of JSON objects, each representing a task that requires Python, JSON, or a Regex to complete.
Return only a JSON array. Do not include any explanation, markdown, or text outside the JSON.
Example output:

[
  {
    "task": "Description of task",
    "format": "The format is one of three types: json, python, or regex.",
    "solution_criteria": "Key criteria used to judge whether the output correctly solves the task"
  },
  ...additional
]

* Focus on tasks that can be solved by writing a single Python function, a single JSON object,
  or a single regex
* Focus on tasks that do not require writing much code

Please generate {num_cases} objects.
"""


# Classes
class PromptEvaluator:
    """Work-in-progress: a reusable, configurable version of this module."""

    def generate_dataset(
        self,
        task_description: str,
        prompt_inputs_spec: dict[str, str] | None = None,
        output_file: Path = DATASET_PATH,
        num_cases: int = 1,
    ) -> None:
        raise NotImplementedError


# Functions
def _ask(prompt: str, client: anthropic.Anthropic | None = None, system: str | None = None) -> str:
    """Send a single-turn prompt and return the response text."""
    session = ChatSession(system=system, client=client)
    session.add_message(USER_ROLE, prompt)
    return session.chat_text()


def _parse_json(text: str) -> Any:
    """Parse JSON, ignoring an optional Markdown code fence around it."""
    text = text.strip()
    fence = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text, flags=re.DOTALL)
    if fence:
        text = fence.group(1)
    return json.loads(text)


def generate_dataset(num_cases: int = 3, client: anthropic.Anthropic | None = None) -> list[dict]:
    """Ask Claude to generate test cases (``task``, ``format``, ``solution_criteria``)."""
    prompt = DATASET_PROMPT.replace("{num_cases}", str(num_cases))
    return _parse_json(_ask(prompt, client, system=JSON_ONLY_SYSTEM_PROMPT))


def save_dataset(dataset: list[dict], path: Path = DATASET_PATH) -> None:
    """Write the dataset to a JSON file."""
    with open(path, "w", encoding="utf-8") as file:
        json.dump(dataset, file, indent=2)


def load_dataset(path: Path = DATASET_PATH) -> list[dict]:
    """Read the dataset from a JSON file."""
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def run_prompt(test_case: dict, client: anthropic.Anthropic | None = None) -> str:
    """Merge the prompt with the test case and return Claude's output."""
    prompt = f"""
Please solve the following task:
{test_case["task"]}
* Respond only with Python, JSON, or a plain Regex
* Do not add any comments or commentary or explanation or markdown to the code
"""
    return _ask(prompt, client)


def grade_by_model(test_case: dict, output: str, client: anthropic.Anthropic | None = None) -> dict:
    """Let Claude review the output; returns a dict with ``score`` and ``reasoning``."""
    eval_prompt = f"""
You are an expert code reviewer. Evaluate this AI-generated solution.

Task: {test_case["task"]}
Solution: {output}
Solution criteria: {test_case["solution_criteria"]}

Provide your evaluation as a structured JSON object with:
- "strengths": An array of 1-3 key strengths
- "weaknesses": An array of 1-3 key areas for improvement
- "reasoning": A concise explanation of your assessment
- "score": A number between 1-10
"""
    return _parse_json(_ask(eval_prompt, client, system=JSON_ONLY_SYSTEM_PROMPT))


def validate_python(text: str) -> int:
    """Return ``MAX_SCORE`` if the text is valid Python syntax, else 0."""
    try:
        ast.parse(text.strip())
    except SyntaxError:
        return 0
    return MAX_SCORE


def validate_json(text: str) -> int:
    """Return ``MAX_SCORE`` if the text is valid JSON, else 0."""
    try:
        json.loads(text.strip())
    except json.JSONDecodeError:
        return 0
    return MAX_SCORE


def validate_regex(text: str) -> int:
    """Return ``MAX_SCORE`` if the text compiles as a regex, else 0."""
    try:
        re.compile(text.strip())
    except re.error:
        return 0
    return MAX_SCORE


VALIDATORS = {"python": validate_python, "json": validate_json, "regex": validate_regex}


def grade_by_code(test_case: dict, output: str) -> int:
    """Validate the output syntax according to the test case format.

    Raises:
        ValueError: If the format is not ``python``, ``json`` or ``regex``.
    """
    validator = VALIDATORS.get(test_case["format"])
    if validator is None:
        raise ValueError(f"Unknown format: {test_case['format']}")
    return validator(output)


def run_test_case(test_case: dict, client: anthropic.Anthropic | None = None) -> dict:
    """Run the prompt for one test case and grade it by model and by code."""
    output = run_prompt(test_case, client)
    model_eval = grade_by_model(test_case, output, client)
    code_score = grade_by_code(test_case, output)
    return {
        "output": output,
        "test_case": test_case,
        "score": (model_eval["score"] + code_score) / 2,
        "reasoning": model_eval["reasoning"],
    }


def run_eval(dataset: list[dict], client: anthropic.Anthropic | None = None) -> list[dict]:
    """Run every test case and print the average score."""
    results = [run_test_case(test_case, client) for test_case in dataset]
    if results:
        print(f"Average score: {mean(result['score'] for result in results)}")
    return results
