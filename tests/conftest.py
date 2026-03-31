import os

import pytest

os.environ.setdefault("OPEN_LIBRARY", "0")


@pytest.fixture
def app(monkeypatch):
    import app as app_module

    monkeypatch.setattr(app_module, "log_decode", lambda *args, **kwargs: None)

    def stub_parse(isbn: str):
        return {
            "prefix": isbn[:3],
            "group_code": "0",
            "registrant": "123",
            "publication": "456",
            "check_digit": isbn[12],
            "country_region": "English-speaking countries",
            "language": "English",
        }

    monkeypatch.setattr(app_module, "parse_isbn13", stub_parse)
    monkeypatch.setattr(app_module, "get_history", lambda limit=15: [])

    app_module.app.config.update(TESTING=True)
    yield app_module.app


@pytest.fixture
def client(app):
    return app.test_client()
