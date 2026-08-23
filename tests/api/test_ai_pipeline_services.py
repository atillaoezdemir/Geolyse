from contextlib import contextmanager
from types import SimpleNamespace
from uuid import uuid4

from services.api.src.ai_pipeline.services import (
    _normalize_website_url,
    get_or_create_site_project,
)


def test_normalize_website_url_removes_trailing_punctuation() -> None:
    assert (
        _normalize_website_url("https://fiw.thws.de/fakultaet/.")
        == "https://fiw.thws.de/fakultaet"
    )


def test_normalize_website_url_adds_https_and_strips_trailing_slash() -> None:
    assert _normalize_website_url("fiw.thws.de/fakultaet/") == "https://fiw.thws.de/fakultaet"


def test_site_project_splits_full_url_into_host_and_path_scope(mocker) -> None:
    @contextmanager
    def session_context():
        yield mocker.Mock()

    mocker.patch(
        "services.api.src.ai_pipeline.services.get_session",
        side_effect=session_context,
    )
    mocker.patch(
        "services.api.src.ai_pipeline.services.ProjectRepository.find_by_domain",
        return_value=None,
    )
    project_id = uuid4()
    create = mocker.patch(
        "services.api.src.ai_pipeline.services.ProjectRepository.create",
        side_effect=lambda **kwargs: SimpleNamespace(id=project_id, **kwargs),
    )

    result = get_or_create_site_project(
        "https://www.uni-bamberg.de/studium/",
        name="University of Bamberg",
    )

    assert result[0] == project_id
    assert create.call_args.kwargs["allowed_hosts"] == ["www.uni-bamberg.de"]
    assert create.call_args.kwargs["include_path_prefixes"] == ["/studium"]
    assert create.call_args.kwargs["exclude_path_prefixes"] == []
