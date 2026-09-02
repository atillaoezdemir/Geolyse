from __future__ import annotations

from fastapi.testclient import TestClient
from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import UUID


def _formal_report(*, completed: bool = False) -> SimpleNamespace:
    return SimpleNamespace(
        id=UUID("87654321-4321-8765-4321-876543218765"),
        project_id=UUID("12345678-1234-5678-1234-567812345678"),
        source_pipeline_run_id=UUID("22345678-1234-5678-1234-567812345678"),
        generation_pipeline_run_id=UUID("32345678-1234-5678-1234-567812345678"),
        language=SimpleNamespace(value="en"), status=SimpleNamespace(value="completed" if completed else "queued"),
        document_number="GEO-20260902-87654321", archive_version=1, created_at=datetime.now(timezone.utc),
        file_name="report.pdf" if completed else None, generated_at=datetime.now(timezone.utc) if completed else None,
        error_message=None, provider="gemini", model="gemini-3.1-flash-lite", input_tokens=12,
        output_tokens=3, thinking_tokens=2, total_tokens=17, estimated_cost=None, cost_currency="USD",
        pdf_content=b"%PDF" if completed else None, source_snapshot={}, narrative={},
    )


def test_formal_report_routes_create_list_and_download(client: TestClient, mocker) -> None:
    report = _formal_report(completed=True)
    mocker.patch("services.api.src.reports.router.create_formal_report", return_value=report)
    mocker.patch("services.api.src.reports.router.list_formal_reports", return_value=[report])
    mocker.patch("services.api.src.reports.router.get_formal_report", return_value=report)
    project_id = "12345678-1234-5678-1234-567812345678"

    create = client.post(f"/reports/projects/{project_id}/formal-reports", json={
        "source_pipeline_run_id": "22345678-1234-5678-1234-567812345678", "language": "en",
    })
    listing = client.get(f"/reports/projects/{project_id}/formal-reports")
    download = client.get(f"/reports/projects/{project_id}/formal-reports/{report.id}/download")
    preview = client.get(f"/reports/projects/{project_id}/formal-reports/{report.id}/preview")

    assert create.status_code == 202
    assert listing.status_code == 200
    assert listing.json()[0]["download_url"].endswith("/download")
    assert listing.json()[0]["preview_url"].endswith("/preview")
    assert download.status_code == 200
    assert download.headers["content-type"].startswith("application/pdf")
    assert preview.headers["content-disposition"].startswith("inline")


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


def test_pdf_reports_return_404_for_unknown_documents(client: TestClient, mocker) -> None:
    mocker.patch("services.api.src.reports.router.get_project_pdf_documents", return_value=None)
    mocker.patch("services.api.src.reports.router.get_project_pdf_document_detail", return_value=None)
    project_id = "12345678-1234-5678-1234-567812345678"
    pdf_id = "87654321-4321-8765-4321-876543218765"

    list_response = client.get(f"/reports/projects/{project_id}/pdfs")
    detail_response = client.get(f"/reports/projects/{project_id}/pdfs/{pdf_id}")

    assert list_response.status_code == 404
    assert list_response.json()["detail"] == "Project not found"
    assert detail_response.status_code == 404
    assert detail_response.json()["detail"] == "Project PDF document not found"
