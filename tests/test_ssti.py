from examples.vulnerable_endpoints.SSTI.ssti import get_greeting

def test_get_greeting_returns_user_input():
    result = get_greeting("Hello Okan!")

    assert result == "Hello Okan!"  # nosec B101


def test_get_greeting_returns_default_when_empty():
    result = get_greeting("")

    assert result == "Hello Guest!"  # nosec B101