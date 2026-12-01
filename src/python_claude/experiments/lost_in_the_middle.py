"""Check whether Claude finds a fact buried in the middle of a long prompt."""

# Third-party imports
import anthropic

# Project imports
from python_claude.config import DEFAULT_MAX_TOKENS, get_client
from python_claude.messages import extract_text

# Constants
HAIKU_MODEL = "claude-haiku-4-5"


# Functions
def run_trials(
    prompt: str,
    expected: str,
    trials: int = 3,
    client: anthropic.Anthropic | None = None,
    model: str = HAIKU_MODEL,
) -> list[bool]:
    """Ask the same prompt several times and check if the answer contains ``expected``.

    Returns:
        One boolean per trial.
    """
    client = client or get_client()
    outcomes = []
    for trial in range(1, trials + 1):
        response = client.messages.create(
            model=model,
            max_tokens=DEFAULT_MAX_TOKENS,
            messages=[{"role": "user", "content": prompt}],
        )
        answer = extract_text(response)
        found = expected in answer
        print(f"Trial {trial} answer: {answer}")
        print(f"Trial {trial} contains expected value: {found}")
        outcomes.append(found)
    return outcomes
