from python_claude.thinking import chat_with_thinking


def test_chat_with_thinking_enables_adaptive_thinking(fake_client):
    chat_with_thinking([{"role": "user", "content": "Q"}], effort="high", client=fake_client)

    kwargs = fake_client.messages.create.call_args.kwargs
    assert kwargs["thinking"]["type"] == "adaptive"
    assert kwargs["output_config"] == {"effort": "high"}
