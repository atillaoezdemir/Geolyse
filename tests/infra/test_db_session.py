from __future__ import annotations

import pytest

from infra.db.session import _read_database_url


def test_database_url_is_the_single_runtime_source(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "sqlite:///runtime.db")
    monkeypatch.setenv("LOCAL_DATABASE_URL", "sqlite:///legacy.db")

    assert _read_database_url() == "sqlite:///runtime.db"


def test_database_url_is_required(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("LOCAL_DATABASE_URL", "sqlite:///legacy.db")

    with pytest.raises(RuntimeError, match="DATABASE_URL must be set"):
        _read_database_url()
