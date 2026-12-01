from conftest import fake_message, text_block

from python_claude.experiments.lost_in_the_middle import run_trials
from python_claude.thinking import chat_with_thinking


def test_chat_with_thinking_enables_adaptive_thinking(fake_client):
    chat_with_thinking([{"role": "user", "content": "Q"}], effort="high", client=fake_client)

    kwargs = fake_client.messages.create.call_args.kwargs
    assert kwargs["thinking"]["type"] == "adaptive"
    assert kwargs["output_config"] == {"effort": "high"}


def test_run_trials_checks_each_answer(fake_client):
    fake_client.messages.create.side_effect = [
        fake_message(text_block("The code is ABC")),
        fake_message(text_block("No idea")),
    ]

    assert run_trials("prompt", "ABC", trials=2, client=fake_client) == [True, False]
