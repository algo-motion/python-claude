"""Interactive streaming chatbot in the terminal."""

# Third-party imports
import anthropic

# Project imports
from python_claude.chat.session import ASSISTANT_ROLE, USER_ROLE, ChatSession

# Constants
SYSTEM_PROMPT = "Explain concisely and clearly, without using technical jargon"


# Functions
def run_conversation() -> None:
    """Chat until the user presses Ctrl+C or Ctrl+D."""
    session = ChatSession(system=SYSTEM_PROMPT)
    while True:
        question = input("YOUR QUESTION\n")
        session.add_message(USER_ROLE, question)
        answer = session.stream()
        session.add_message(ASSISTANT_ROLE, answer)


# Main
if __name__ == "__main__":
    try:
        run_conversation()
    except anthropic.AuthenticationError:
        print("Invalid API key")
    except EOFError, KeyboardInterrupt:
        pass
