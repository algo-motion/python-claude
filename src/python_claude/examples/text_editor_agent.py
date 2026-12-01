"""Let Claude read and edit files in the project with the text editor tool."""

# Project imports
from python_claude.config import PROJECT_ROOT
from python_claude.tools.text_editor import TextEditor, run_editor_agent

# Main
if __name__ == "__main__":
    editor = TextEditor(PROJECT_ROOT)
    messages = []
    try:
        while True:
            question = input("\nUSER QUESTION\n")
            print(f"\nFINAL ANSWER\n{run_editor_agent(question, messages, editor)}")
    except EOFError, KeyboardInterrupt:
        pass
