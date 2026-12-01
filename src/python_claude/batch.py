"""Send many prompts at once with the Message Batches API."""

# Standard library imports
import time
from collections.abc import Iterable
from typing import Any

# Third-party imports
import anthropic

# Project imports
from python_claude.config import DEFAULT_MODEL, get_client
from python_claude.messages import extract_text

# Constants
BATCH_MAX_TOKENS = 1000
POLL_SECONDS = 60


# Functions
def create_batch(
    prompts: dict[str, str], client: anthropic.Anthropic | None = None, model: str = DEFAULT_MODEL
) -> str:
    """Create a batch with one request per prompt.

    Args:
        prompts: Mapping of ``custom_id`` to prompt text.

    Returns:
        The batch ID.
    """
    client = client or get_client()
    requests = [
        {
            "custom_id": custom_id,
            "params": {
                "model": model,
                "max_tokens": BATCH_MAX_TOKENS,
                "messages": [{"role": "user", "content": prompt}],
            },
        }
        for custom_id, prompt in prompts.items()
    ]
    return client.messages.batches.create(requests=requests).id


def wait_for_batch(
    batch_id: str, poll_seconds: float = POLL_SECONDS, client: anthropic.Anthropic | None = None
) -> None:
    """Block until the batch has finished processing."""
    client = client or get_client()
    while client.messages.batches.retrieve(batch_id).processing_status != "ended":
        print(f"Batch {batch_id} is running")
        time.sleep(poll_seconds)


def collect_results(results: Iterable[Any]) -> dict[str, str]:
    """Map each succeeded ``custom_id`` to its response text; report the others."""
    texts = {}
    for item in results:
        match item.result.type:
            case "succeeded":
                texts[item.custom_id] = extract_text(item.result.message)
            case "errored" | "expired" | "canceled" as status:
                print(f"Batch item {item.custom_id} is {status}")
    return texts


def run_batch(prompts: dict[str, str], client: anthropic.Anthropic | None = None) -> dict[str, str]:
    """Create a batch, wait for it and return the response texts."""
    client = client or get_client()
    batch_id = create_batch(prompts, client)
    wait_for_batch(batch_id, client=client)
    return collect_results(client.messages.batches.results(batch_id))
