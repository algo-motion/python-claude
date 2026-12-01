"""Ask one question and let Claude use the date/time tools."""

# Third-party imports
import anthropic

# Project imports
from python_claude.chat.session import ASSISTANT_ROLE, USER_ROLE, ChatSession
from python_claude.messages import extract_text
from python_claude.tools.datetime_tools import TOOL_SCHEMAS, run_tools


# Functions
def ask_with_tools(question: str, session: ChatSession | None = None) -> str:
    """Run the tool-use loop until Claude gives a final answer."""
    session = session or ChatSession()
    session.add_message(USER_ROLE, question)
    while True:
        response = session.chat(tools=TOOL_SCHEMAS)
        session.add_message(ASSISTANT_ROLE, response.content)
        if response.stop_reason != "tool_use":
            return extract_text(response)
        session.add_message(USER_ROLE, run_tools(response))


# Main
if __name__ == "__main__":
    try:
        question = input("YOUR QUESTION\n")
        print(f"AI ANSWER\n{ask_with_tools(question)}")
    except anthropic.AuthenticationError:
        print("Invalid API key")
