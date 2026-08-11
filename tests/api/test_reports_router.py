from __future__ import annotations

from fastapi.testclient import TestClient


def test_report_pages_returns_404_for_unknown_project(client: TestClient, mocker) -> None:
    mocker.patch(
        "services.api.src.reports.router.get_project_report_pages",
        return_value=None,
    )

    response = client.get("/reports/projects/12345678-1234-5678-1234-567812345678/pages")

    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found"


def test_report_page_detail_returns_404_for_unknown_project_or_page(
    client: TestClient,
    mocker,
) -> None:
    mocker.patch(
        "services.api.src.reports.router.get_project_report_page_detail",
        return_value=None,
    )

    response = client.get(
        "/reports/projects/12345678-1234-5678-1234-567812345678"
        "/pages/87654321-4321-8765-4321-876543218765"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Project page not found"
