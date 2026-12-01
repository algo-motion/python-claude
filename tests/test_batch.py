from types import SimpleNamespace
from unittest.mock import MagicMock

from conftest import fake_message, text_block

from python_claude.batch import collect_results, create_batch, run_batch


def item(custom_id, result_type, text=""):
    message = fake_message(text_block(text)) if result_type == "succeeded" else None
    return SimpleNamespace(
        custom_id=custom_id, result=SimpleNamespace(type=result_type, message=message)
    )


def test_collect_results_keeps_succeeded_and_reports_others(capsys):
    results = [item("a", "succeeded", "ok"), item("b", "errored"), item("c", "expired")]

    assert collect_results(results) == {"a": "ok"}
    output = capsys.readouterr().out
    assert "b is errored" in output
    assert "c is expired" in output


def test_create_batch_builds_one_request_per_prompt(fake_client):
    fake_client.messages.batches.create.return_value.id = "batch_1"

    assert create_batch({"p1": "one", "p2": "two"}, client=fake_client) == "batch_1"
    requests = fake_client.messages.batches.create.call_args.kwargs["requests"]
    assert [request["custom_id"] for request in requests] == ["p1", "p2"]
    assert requests[1]["params"]["messages"] == [{"role": "user", "content": "two"}]


def test_run_batch_waits_until_ended(monkeypatch):
    monkeypatch.setattr("python_claude.batch.time.sleep", lambda seconds: None)
    client = MagicMock()
    client.messages.batches.create.return_value.id = "batch_1"
    client.messages.batches.retrieve.side_effect = [
        SimpleNamespace(processing_status="in_progress"),
        SimpleNamespace(processing_status="ended"),
    ]
    client.messages.batches.results.return_value = [item("p1", "succeeded", "done")]

    assert run_batch({"p1": "one"}, client=client) == {"p1": "done"}
    assert client.messages.batches.retrieve.call_count == 2
