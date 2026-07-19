from typing import Any

from fastapi.testclient import TestClient

from services.api.src.crawl.schemas import PagePreviewResponseDto


class TestCrawlRouter:
    def test_get_run_page_previews_success(
        self,
        client: TestClient,
        mocker,
    ) -> None:
        mock_previews = [
            PagePreviewResponseDto(
                url="https://example.com/page-1",
                h1="Example headline",
                first_500_words="Preview text one",
            ),
            PagePreviewResponseDto(
                url="https://example.com/page-2",
                h1="Second headline",
                first_500_words="Preview text two",
            ),
        ]

        mock_get_page_previews = mocker.patch(
            "services.api.src.crawl.router.get_page_previews_by_run_id",
            return_value=mock_previews,
        )

        response = client.get("/runs/12345678-1234-5678-1234-567812345678/page-previews")

        assert response.status_code == 200
        data: list[dict[str, Any]] = response.json()
        assert data == [
            {
                "url": "https://example.com/page-1",
                "h1": "Example headline",
                "first_500_words": "Preview text one",
            },
            {
                "url": "https://example.com/page-2",
                "h1": "Second headline",
                "first_500_words": "Preview text two",
            },
        ]
        mock_get_page_previews.assert_called_once_with(
            "12345678-1234-5678-1234-567812345678",
        )

    def test_get_run_page_previews_not_found(
        self,
        client: TestClient,
        mocker,
    ) -> None:
        mock_get_page_previews = mocker.patch(
            "services.api.src.crawl.router.get_page_previews_by_run_id",
            return_value=None,
        )

        response = client.get("/runs/12345678-1234-5678-1234-567812345678/page-previews")

        assert response.status_code == 404
        assert response.json() == {"detail": "Crawl run not found"}
        mock_get_page_previews.assert_called_once_with(
            "12345678-1234-5678-1234-567812345678",
        )
