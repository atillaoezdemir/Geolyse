from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from uuid import UUID, uuid4

from packages.core.db.models.CrawlRun import CrawlRunStatus
from services.api.src.crawl.schemas import CrawlRunPayloadDto
from services.api.src.crawl.services import get_page_previews_by_run_id, save_crawler_output


FIXTURE_PATH = Path(__file__).resolve().parents[1] / "fixtures" / "fake_crawler_output.json"


class TestCrawlServices:
    def test_save_crawler_output_creates_run_pages_and_snapshots(
        self,
        mocker,
    ) -> None:
        payload = CrawlRunPayloadDto.parse_obj(
            json.loads(FIXTURE_PATH.read_text(encoding="utf-8")),
        )
        fake_session = object()
        created_run_id = uuid4()

        mock_get_session = mocker.patch("services.api.src.crawl.services.get_session")
        mock_get_session.return_value.__enter__.return_value = fake_session
        mock_get_session.return_value.__exit__.return_value = False

        created_run = mocker.Mock(id=created_run_id)
        mock_create_run = mocker.patch(
            "services.api.src.crawl.services.CrawlRunRepository.create",
            return_value=created_run,
        )
        mock_create_page = mocker.patch(
            "services.api.src.crawl.services.PageRepository.create",
            side_effect=[mocker.Mock(id=uuid4()), mocker.Mock(id=uuid4())],
        )
        mock_create_snapshot = mocker.patch(
            "services.api.src.crawl.services.PageSnapshotRepository.create",
        )

        run_id = save_crawler_output(payload)

        assert run_id == created_run_id
        mock_create_run.assert_called_once_with(
            session=fake_session,
            project_id=UUID(payload.project_id) if payload.project_id else None,
            status=CrawlRunStatus.COMPLETED,
            started_at=payload.started_at,
            finished_at=payload.finished_at,
        )
        assert mock_create_page.call_count == 2
        assert mock_create_snapshot.call_count == 2

    def test_get_page_previews_by_run_id_returns_exact_contract(
        self,
        mocker,
    ) -> None:
        fake_session = mocker.Mock()
        run_id = "12345678-1234-5678-1234-567812345678"
        run_uuid = UUID(run_id)

        mock_get_session = mocker.patch("services.api.src.crawl.services.get_session")
        mock_get_session.return_value.__enter__.return_value = fake_session
        mock_get_session.return_value.__exit__.return_value = False

        mocker.patch(
            "services.api.src.crawl.services.CrawlRunRepository.find_by_id",
            return_value=mocker.Mock(id=run_uuid),
        )
        mock_find_previews = mocker.patch(
            "services.api.src.crawl.services.PageRepository.find_previews_by_run_id",
            return_value=[
                SimpleNamespace(
                    url="https://example.com/page-1",
                    h1="Example headline",
                    first_500_words="Preview text one",
                ),
                SimpleNamespace(
                    url="https://example.com/page-2",
                    h1="Second headline",
                    first_500_words="Preview text two",
                ),
            ],
        )

        previews = get_page_previews_by_run_id(run_id)

        mock_find_previews.assert_called_once_with(
            session=fake_session,
            run_id=run_uuid,
        )

        assert [preview.dict() for preview in previews or []] == [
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

    def test_get_page_previews_by_run_id_returns_none_when_run_missing(
        self,
        mocker,
    ) -> None:
        fake_session = mocker.Mock()

        mock_get_session = mocker.patch("services.api.src.crawl.services.get_session")
        mock_get_session.return_value.__enter__.return_value = fake_session
        mock_get_session.return_value.__exit__.return_value = False

        mocker.patch(
            "services.api.src.crawl.services.CrawlRunRepository.find_by_id",
            return_value=None,
        )
        mock_find_previews = mocker.patch(
            "services.api.src.crawl.services.PageRepository.find_previews_by_run_id",
        )

        previews = get_page_previews_by_run_id("12345678-1234-5678-1234-567812345678")

        assert previews is None
        mock_find_previews.assert_not_called()
