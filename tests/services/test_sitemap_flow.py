from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import sys
from types import SimpleNamespace
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "services" / "pipeline" / "src"))

from flows.sitemap_flow import sitemap_flow


@contextmanager
def _session_context(fake_session):
    yield fake_session


class TestSitemapFlow:
    def test_sitemap_flow_limits_sitemap_entries_before_upsert(
        self,
        mocker,
    ) -> None:
        fake_session = mocker.Mock()
        project_id = uuid4()
        sitemap_entries = [
            {"url": f"https://example.com/page-{index}/", "lastmod": None}
            for index in range(5)
        ]

        mocker.patch(
            "flows.sitemap_flow.get_session",
            return_value=_session_context(fake_session),
        )
        mocker.patch(
            "flows.sitemap_flow.ProjectRepository.find_by_id",
            return_value=mocker.Mock(
                id=project_id,
                domain="example.com",
                include_url_prefixes=[],
                exclude_url_prefixes=[],
            ),
        )
        mocker.patch(
            "flows.sitemap_flow._fetch_sitemap_entries",
            return_value=sitemap_entries,
        )
        mock_upsert = mocker.patch(
            "flows.sitemap_flow.URLRepository.upsert",
            side_effect=lambda **kwargs: SimpleNamespace(url=kwargs["url"]),
        )
        mocker.patch(
            "flows.sitemap_flow.UrlDiscoveryService.discover_pdf_links_for_pages",
            return_value={},
        )

        sitemap_flow.fn(
            project_id=project_id,
            sitemap_url="https://example.com/sitemap.xml",
            seed_url="https://example.com",
            max_discovered_urls=2,
        )

        assert mock_upsert.call_count == 2
        assert mock_upsert.call_args_list[0].kwargs["url"] == "https://example.com/page-0/"
        assert mock_upsert.call_args_list[1].kwargs["url"] == "https://example.com/page-1/"

    def test_sitemap_flow_filters_entries_before_limit(
        self,
        mocker,
    ) -> None:
        fake_session = mocker.Mock()
        project_id = uuid4()
        sitemap_entries = [
            {"url": "https://example.com/news/item-1", "lastmod": None},
            {"url": "https://example.com/studium/program-a", "lastmod": None},
            {"url": "https://example.com/international/overview", "lastmod": None},
            {"url": "https://example.com/beratung-und-service/contact", "lastmod": None},
            {"url": "https://example.com/international/private-area", "lastmod": None},
        ]

        mocker.patch(
            "flows.sitemap_flow.get_session",
            return_value=_session_context(fake_session),
        )
        mocker.patch(
            "flows.sitemap_flow.ProjectRepository.find_by_id",
            return_value=mocker.Mock(
                id=project_id,
                domain="example.com",
                include_url_prefixes=["/studium", "international", "/beratung-und-service/"],
                exclude_url_prefixes=["/international/private-area", "/news"],
            ),
        )
        mocker.patch(
            "flows.sitemap_flow._fetch_sitemap_entries",
            return_value=sitemap_entries,
        )
        mock_upsert = mocker.patch(
            "flows.sitemap_flow.URLRepository.upsert",
            side_effect=lambda **kwargs: SimpleNamespace(url=kwargs["url"]),
        )
        mocker.patch(
            "flows.sitemap_flow.UrlDiscoveryService.discover_pdf_links_for_pages",
            return_value={},
        )

        sitemap_flow.fn(
            project_id=project_id,
            sitemap_url="https://example.com/sitemap.xml",
            seed_url="https://example.com",
            max_discovered_urls=2,
        )

        assert mock_upsert.call_count == 2
        assert mock_upsert.call_args_list[0].kwargs["url"] == "https://example.com/studium/program-a"
        assert (
            mock_upsert.call_args_list[1].kwargs["url"]
            == "https://example.com/international/overview"
        )

    def test_sitemap_flow_prioritizes_entries_before_limit(
        self,
        mocker,
    ) -> None:
        fake_session = mocker.Mock()
        project_id = uuid4()
        sitemap_entries = [
            {"url": "https://www.thws.de/generic/", "lastmod": None},
            {"url": "https://www.thws.de/studieninteressierte/bewerbung/", "lastmod": None},
            {"url": "https://fiw.thws.de/fakultaet/", "lastmod": None},
            {"url": "https://fiw.thws.de/studienangebot/informatik/", "lastmod": None},
        ]

        mocker.patch(
            "flows.sitemap_flow.get_session",
            return_value=_session_context(fake_session),
        )
        mocker.patch(
            "flows.sitemap_flow.ProjectRepository.find_by_id",
            return_value=mocker.Mock(
                id=project_id,
                domain="www.thws.de",
                include_url_prefixes=[],
                exclude_url_prefixes=[],
            ),
        )
        mocker.patch(
            "flows.sitemap_flow._fetch_sitemap_entries",
            return_value=sitemap_entries,
        )
        mocker.patch("flows.sitemap_flow.UrlDiscoveryService.discover_pdf_links_for_pages")
        mock_upsert = mocker.patch(
            "flows.sitemap_flow.URLRepository.upsert",
        )

        sitemap_flow.fn(
            project_id=project_id,
            sitemap_url="https://www.thws.de/sitemap.xml",
            seed_url="https://www.thws.de",
            max_discovered_urls=2,
        )

        assert mock_upsert.call_count == 2
        assert (
            mock_upsert.call_args_list[0].kwargs["url"]
            == "https://fiw.thws.de/studienangebot/informatik/"
        )
        assert (
            mock_upsert.call_args_list[1].kwargs["url"]
            == "https://www.thws.de/studieninteressierte/bewerbung/"
        )
