"""Run the prompt evaluation on the saved dataset.

Use ``--generate`` to create a new dataset first.
"""

# Standard library imports
import json
import sys

# Project imports
from python_claude.evaluation import prompt_eval

# Main
if __name__ == "__main__":
    if "--generate" in sys.argv:
        prompt_eval.save_dataset(prompt_eval.generate_dataset())
    results = prompt_eval.run_eval(prompt_eval.load_dataset())
    print(json.dumps(results, indent=2))
