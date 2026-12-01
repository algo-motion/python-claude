from unittest.mock import MagicMock

from conftest import fake_message, text_block

from python_claude.chat.session import ASSISTANT_ROLE, USER_ROLE, ChatSession


def _last_call_kwargs(client):
    return client.messages.create.call_args.kwargs


def test_chat_sends_model_tokens_and_history(fake_client):
    session = ChatSession(model="m", max_tokens=5, client=fake_client)
    session.add_message(USER_ROLE, "Hi")

    session.chat()

    assert _last_call_kwargs(fake_client) == {
        "model": "m",
        "max_tokens": 5,
        "messages": [{"role": USER_ROLE, "content": "Hi"}],
    }


def test_system_prompt_can_be_set_and_cleared(fake_client):
    session = ChatSession(client=fake_client)

    session.set_system_prompt("Be brief")
    session.chat()
    assert _last_call_kwargs(fake_client)["system"] == "Be brief"

    session.set_system_prompt(None)
    session.chat()
    assert "system" not in _last_call_kwargs(fake_client)


def test_tools_do_not_leak_into_later_calls(fake_client):
    session = ChatSession(client=fake_client)

    session.chat(tools=[{"name": "tool"}])
    assert _last_call_kwargs(fake_client)["tools"] == [{"name": "tool"}]

    session.chat()
    assert "tools" not in _last_call_kwargs(fake_client)


def test_chat_text_returns_response_text(fake_client):
    fake_client.messages.create.return_value = fake_message(text_block("Answer"))
    session = ChatSession(client=fake_client)
    session.add_message(USER_ROLE, "Q")
    session.add_message(ASSISTANT_ROLE, "A")

    assert session.chat_text() == "Answer"


def test_stream_returns_full_text_and_prints_it(fake_client, capsys):
    stream = MagicMock()
    stream.text_stream = iter(["Hel", "lo"])
    fake_client.messages.stream.return_value.__enter__.return_value = stream
    session = ChatSession(system="sys", client=fake_client)

    assert session.stream() == "Hello"
    assert "Hello" in capsys.readouterr().out
    assert fake_client.messages.stream.call_args.kwargs["system"] == "sys"
