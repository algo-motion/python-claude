"""Ask a question with adaptive thinking enabled."""

# Project imports
from python_claude.chat.session import USER_ROLE
from python_claude.thinking import chat_with_thinking

# Constants
QUESTION = "Think before answering: analyze the Vietnamese real estate market"

# Main
if __name__ == "__main__":
    response = chat_with_thinking([{"role": USER_ROLE, "content": QUESTION}])
    for block in response.content:
        if block.type == "thinking":
            print(f"THINKING\n{block.thinking}\n")
        elif block.type == "text":
            print(f"ANSWER\n{block.text}")
