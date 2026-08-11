from services.api.src.ai_pipeline.services import _normalize_website_url


def test_normalize_website_url_removes_trailing_punctuation() -> None:
    assert (
        _normalize_website_url("https://fiw.thws.de/fakultaet/.")
        == "https://fiw.thws.de/fakultaet"
    )


def test_normalize_website_url_adds_https_and_strips_trailing_slash() -> None:
    assert _normalize_website_url("fiw.thws.de/fakultaet/") == "https://fiw.thws.de/fakultaet"
