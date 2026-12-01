"""Chat with a Claude Managed Agent through sessions and events.

Required environment variables (in ``.env``):
    ANTHROPIC_API_KEY
    AGENT_ID          # Console > Manage agents
    ENVIRONMENT_ID    # Console > Manage environments
"""

# Third-party imports
import anthropic

# Project imports
from python_claude.config import get_client, require_env

# Constants
EXIT_COMMANDS = ("exit", "quit")


# Functions
def run_chat(client: anthropic.Anthropic | None = None) -> None:
    """Create a session and chat with the agent in the terminal."""
    client = client or get_client()
    session = client.beta.sessions.create(
        agent=require_env("AGENT_ID"),
        environment_id=require_env("ENVIRONMENT_ID"),
        title="Chat from a Python app",
    )
    print(f"Created session: {session.id}")
    print("Type your question (type 'exit' to quit)\n")

    # Open the event stream once and reuse it for the whole conversation
    with client.beta.sessions.events.stream(session.id) as stream:
        events = iter(stream)
        while True:
            try:
                text = input("You: ").strip()
            except EOFError, KeyboardInterrupt:
                break
            if not text:
                continue
            if text.lower() in EXIT_COMMANDS:
                break

            client.beta.sessions.events.send(
                session.id,
                events=[{"type": "user.message", "content": [{"type": "text", "text": text}]}],
            )

            # Read events until the agent becomes idle
            print("Agent: ", end="", flush=True)
            for event in events:
                if event.type == "agent.message":
                    for block in event.content:
                        if block.type == "text":
                            print(block.text, end="", flush=True)
                elif event.type == "agent.tool_use":
                    print(f"\n  [using tool: {event.name}]", flush=True)
                elif event.type == "session.status_idle":
                    print("\n")
                    break

    print(f"Done. Session ID: {session.id}")
