"""Run the lost-in-the-middle experiment on data/midle.txt."""

# Project imports
from python_claude.config import DATA_DIR
from python_claude.experiments.lost_in_the_middle import run_trials
from python_claude.rag.chunking import load_text

# Constants
PROMPT_PATH = DATA_DIR / "midle.txt"
EXPECTED_ANSWER = "L64LG2TJ"

# Main
if __name__ == "__main__":
    run_trials(load_text(PROMPT_PATH), EXPECTED_ANSWER)
