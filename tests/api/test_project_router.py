from __future__ import annotations

from uuid import UUID

from fastapi.testclient import TestClient

from services.api.src.project.schemas import (
    ProjectAnalysisSummaryDto,
    ProjectEvaluationCountsDto,
    ProjectLatestRunDto,
    ProjectPdfCountsDto,
    ProjectCrawlConfigUpdateDto,
    ProjectResponseDto,
    ProjectStatus,
    ProjectUrlCountsDto,
)
from packages.core.pipeline_runs import PipelineRunStatus
from datetime import datetime, timezone


PROJECT_ID = "12345678-1234-5678-1234-567812345678"


def _project_response(**overrides: object) -> ProjectResponseDto:
    values: dict[str, object] = {
        "id": PROJECT_ID,
        "created_at": datetime(2026, 1, 15, tzinfo=timezone.utc),
        "name": "University of Bamberg",
        "domain": "www.uni-bamberg.de",
        "base_url": "https://www.uni-bamberg.de",
        "website_url": "https://www.uni-bamberg.de/",
        "sitemap_url": "https://www.uni-bamberg.de/sitemap.xml",
        "keywords": [],
        "data_sources": [],
        "allowed_hosts": ["www.uni-bamberg.de", "uni-bamberg.de"],
        "include_path_prefixes": ["/studium"],
        "exclude_path_prefixes": ["/admin", "/login"],
        "max_urls": 200,
        "max_depth": 4,
        "max_pdfs": 10,
        "max_pdfs_per_page": 3,
        "worker_limit": 20,
        "ai_limit": 20,
        "respect_robots_txt": True,
        "request_timeout": 10,
        "retry_count": 2,
        "concurrency_limit": 5,
        "scan_interval_minutes": 60,
        "last_scan_at": None,
        "status": ProjectStatus.ACTIVE,
    }
    values.update(overrides)
    return ProjectResponseDto(**values)  # type: ignore[arg-type]


def _crawl_config_payload() -> dict[str, object]:
    return {
        "allowed_hosts": ["www.uni-bamberg.de", "uni-bamberg.de"],
        "include_path_prefixes": ["/studium"],
        "exclude_path_prefixes": ["/admin", "/login"],
        "max_urls": 250,
        "max_depth": 5,
        "max_pdfs": 12,
        "max_pdfs_per_page": 4,
        "worker_limit": 40,
        "ai_limit": 25,
        "respect_robots_txt": True,
        "request_timeout": 8,
        "retry_count": 2,
        "concurrency_limit": 4,
    }


def test_get_projects_returns_crawl_config(client: TestClient, mocker) -> None:
    project = _project_response()
    mocker.patch("services.api.src.project.router.get_all_projects", return_value=[project])

    response = client.get("/projects/")

    assert response.status_code == 200
    payload = response.json()[0]
    assert payload["allowed_hosts"] == ["www.uni-bamberg.de", "uni-bamberg.de"]
    assert payload["include_path_prefixes"] == ["/studium"]
    assert payload["max_depth"] == 4


def test_get_projects_empty(client: TestClient, mocker) -> None:
    mocker.patch("services.api.src.project.router.get_all_projects", return_value=[])
    assert client.get("/projects/").json() == []


def test_get_project_by_id_success(client: TestClient, mocker) -> None:
    get_project = mocker.patch(
        "services.api.src.project.router.get_project_by_id",
        return_value=_project_response(),
    )

    response = client.get(f"/projects/{PROJECT_ID}")

    assert response.status_code == 200
    assert response.json()["domain"] == "www.uni-bamberg.de"
    get_project.assert_called_once_with(UUID(PROJECT_ID))


def test_get_project_by_id_not_found(client: TestClient, mocker) -> None:
    mocker.patch("services.api.src.project.router.get_project_by_id", return_value=None)
    response = client.get("/projects/99999999-9999-9999-9999-999999999999")
    assert response.status_code == 404


def test_get_project_analysis_summary(client: TestClient, mocker) -> None:
    created_at = datetime(2026, 8, 23, tzinfo=timezone.utc)
    summary = ProjectAnalysisSummaryDto(
        project=_project_response(),
        urls=ProjectUrlCountsDto(total=2, pending=0, processing=0, done=2, failed=0),
        pdfs=ProjectPdfCountsDto(total=1, parsed=1, failed=0),
        evaluations=ProjectEvaluationCountsDto(evaluated_pages=0),
        last_crawled_at=created_at,
        last_pdf_fetched_at=created_at,
        latest_run=ProjectLatestRunDto(
            id=PROJECT_ID,
            status=PipelineRunStatus.SUCCEEDED,
            current_stage=None,
            created_at=created_at,
            started_at=created_at,
            completed_at=created_at,
            urls_discovered=2,
            urls_processed=2,
            pdfs_discovered=1,
            pdfs_parsed=1,
            pages_sent_to_llm=0,
            error_count=0,
            provider=None,
            model=None,
        ),
    )
    get_summary = mocker.patch(
        "services.api.src.project.router.get_project_analysis_summary",
        return_value=summary,
    )

    response = client.get(f"/projects/{PROJECT_ID}/analysis-summary")

    assert response.status_code == 200
    assert response.json()["pdfs"]["parsed"] == 1
    get_summary.assert_called_once_with(UUID(PROJECT_ID))


def test_get_project_analysis_summary_not_found(client: TestClient, mocker) -> None:
    mocker.patch("services.api.src.project.router.get_project_analysis_summary", return_value=None)

    response = client.get(f"/projects/{PROJECT_ID}/analysis-summary")

    assert response.status_code == 404
    assert response.json() == {"detail": "Project not found"}


def test_put_project_crawl_config_success(client: TestClient, mocker) -> None:
    payload = _crawl_config_payload()
    update = mocker.patch(
        "services.api.src.project.router.update_project_crawl_config",
        return_value=_project_response(**payload),
    )

    response = client.put(f"/projects/{PROJECT_ID}/crawl-config", json=payload)

    assert response.status_code == 200
    assert response.json()["max_urls"] == 250
    assert response.json()["worker_limit"] == 40
    update.assert_called_once_with(UUID(PROJECT_ID), ProjectCrawlConfigUpdateDto.parse_obj(payload))


def test_put_project_crawl_config_not_found(client: TestClient, mocker) -> None:
    mocker.patch("services.api.src.project.router.update_project_crawl_config", return_value=None)
    response = client.put(
        "/projects/99999999-9999-9999-9999-999999999999/crawl-config",
        json=_crawl_config_payload(),
    )
    assert response.status_code == 404


def test_crawl_config_rejects_full_urls_as_path_prefixes(client: TestClient) -> None:
    payload = _crawl_config_payload()
    payload["include_path_prefixes"] = ["https://www.uni-bamberg.de/studium"]
    response = client.put(f"/projects/{PROJECT_ID}/crawl-config", json=payload)
    assert response.status_code == 422


def test_crawl_config_rejects_urls_as_hosts(client: TestClient) -> None:
    payload = _crawl_config_payload()
    payload["allowed_hosts"] = ["https://www.uni-bamberg.de"]
    response = client.put(f"/projects/{PROJECT_ID}/crawl-config", json=payload)
    assert response.status_code == 422


def test_post_project_success(client: TestClient, mocker) -> None:
    create = mocker.patch(
        "services.api.src.project.router.create_project",
        return_value=_project_response(),
    )
    response = client.post(
        "/projects/",
        json={"name": "University of Bamberg", "website_url": "https://www.uni-bamberg.de"},
    )
    assert response.status_code == 201
    assert create.call_args.args[0].allowed_hosts is None


def test_post_project_rejects_invalid_url(client: TestClient) -> None:
    response = client.post(
        "/projects/", json={"name": "Example", "website_url": "file:///tmp/a"}
    )
    assert response.status_code == 422


def test_patch_project_success(client: TestClient, mocker) -> None:
    update = mocker.patch(
        "services.api.src.project.router.update_project",
        return_value=_project_response(name="Renamed"),
    )
    response = client.patch(f"/projects/{PROJECT_ID}", json={"name": "Renamed"})
    assert response.status_code == 200
    assert update.call_args.args[0] == UUID(PROJECT_ID)


def test_delete_project_success(client: TestClient, mocker) -> None:
    delete = mocker.patch("services.api.src.project.router.delete_project", return_value=True)
    assert client.delete(f"/projects/{PROJECT_ID}").status_code == 204
    delete.assert_called_once_with(UUID(PROJECT_ID))


def test_delete_project_not_found(client: TestClient, mocker) -> None:
    mocker.patch("services.api.src.project.router.delete_project", return_value=False)
    assert client.delete(f"/projects/{PROJECT_ID}").status_code == 404
