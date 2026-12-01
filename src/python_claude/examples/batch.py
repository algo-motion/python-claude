"""Send two prompts with the Message Batches API and print the results."""

# Project imports
from python_claude.batch import run_batch

# Constants
PROMPTS = {
    "prompt01": "Suggest 3 interior design styles that suit a small apartment",
    "prompt02": "Suggest 3 interior design styles for a large apartment",
}

# Main
if __name__ == "__main__":
    print(f"Batch results:\n{run_batch(PROMPTS)}")
