import json
from unittest.mock import MagicMock

import pytest
from conftest import fake_message, text_block

from python_claude.evaluation import prompt_eval


@pytest.mark.parametrize(
    ("validator", "valid", "invalid"),
    [
        (prompt_eval.validate_python, "def f():\n    return 1", "def f(:"),
        (prompt_eval.validate_json, '{"a": 1}', "{a: 1}"),
        (prompt_eval.validate_regex, r"^\d+$", "(abc"),
    ],
)
def test_validators(validator, valid, invalid):
    assert validator(valid) == prompt_eval.MAX_SCORE
    assert validator(invalid) == 0


def test_grade_by_code_uses_format():
    assert prompt_eval.grade_by_code({"format": "json"}, "[]") == prompt_eval.MAX_SCORE


def test_grade_by_code_unknown_format_raises():
    with pytest.raises(ValueError, match="Unknown format"):
        prompt_eval.grade_by_code({"format": "yaml"}, "a: 1")


@pytest.mark.parametrize("text", ['{"a": 1}', '```json\n{"a": 1}\n```', '```\n{"a": 1}\n```'])
def test_parse_json_with_or_without_fence(text):
    assert prompt_eval._parse_json(text) == {"a": 1}


def test_run_eval_scores_each_test_case(capsys):
    client = MagicMock()
    client.messages.create.side_effect = [
        fake_message(text_block('{"key": "value"}')),
        fake_message(text_block(json.dumps({"score": 6, "reasoning": "ok"}))),
    ]
    dataset = [{"task": "Make JSON", "format": "json", "solution_criteria": "valid"}]

    results = prompt_eval.run_eval(dataset, client=client)

    assert results == [
        {
            "output": '{"key": "value"}',
            "test_case": dataset[0],
            "score": 8,
            "reasoning": "ok",
        }
    ]
    grader_call = client.messages.create.call_args_list[1].kwargs
    assert grader_call["system"] == prompt_eval.JSON_ONLY_SYSTEM_PROMPT
    assert "Average score: 8" in capsys.readouterr().out


def test_generate_dataset_asks_for_requested_number(fake_client):
    fake_client.messages.create.return_value = fake_message(text_block("[]"))

    assert prompt_eval.generate_dataset(num_cases=5, client=fake_client) == []
    prompt = fake_client.messages.create.call_args.kwargs["messages"][0]["content"]
    assert "Please generate 5 objects." in prompt


def test_save_and_load_dataset_round_trip(tmp_path):
    path = tmp_path / "dataset.json"
    dataset = [{"task": "t", "format": "regex", "solution_criteria": "c"}]

    prompt_eval.save_dataset(dataset, path)

    assert prompt_eval.load_dataset(path) == dataset
