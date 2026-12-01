"""Ask a question that Claude answers with web search and citations."""

# Project imports
from python_claude.tools.web_search import ask_with_web_search

# Main
if __name__ == "__main__":
    answer, sources = ask_with_web_search(input("\nUSER QUESTION\n"))
    print(f"\nFINAL ANSWER\n{answer}")
    for number, source in enumerate(sources, 1):
        print(f"[{number}] {source}")
