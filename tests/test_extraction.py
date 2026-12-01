from types import SimpleNamespace

from python_claude.extraction import Address, User, extract_user


def test_extract_user_sends_file_content_and_returns_parsed_user(fake_client, tmp_path):
    path = tmp_path / "profile.md"
    path.write_text("Daniel, 34, Portland", encoding="utf-8")
    user = User(name="Daniel", age=34, address=Address(city="Portland", street="Main St"))
    fake_client.messages.parse.return_value = SimpleNamespace(parsed_output=user)

    assert extract_user(path, client=fake_client) == user
    kwargs = fake_client.messages.parse.call_args.kwargs
    assert kwargs["output_format"] is User
    assert "Daniel, 34, Portland" in kwargs["messages"][0]["content"]
