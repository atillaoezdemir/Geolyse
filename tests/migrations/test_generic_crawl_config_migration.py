from __future__ import annotations

from migrations.versions.c4d5e6f7a8b9_add_generic_project_crawl_config import _legacy_prefix


def test_legacy_full_url_is_split_into_host_and_path() -> None:
    assert _legacy_prefix("https://www.uni-bamberg.de/studium/") == (
        "www.uni-bamberg.de",
        "/studium",
    )


def test_legacy_root_url_becomes_root_path() -> None:
    assert _legacy_prefix("https://www.hs-coburg.de") == ("www.hs-coburg.de", "/")


def test_legacy_relative_prefix_is_normalized_without_a_host() -> None:
    assert _legacy_prefix("international/") == (None, "/international")
