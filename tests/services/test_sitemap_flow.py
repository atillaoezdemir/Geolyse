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
    @staticmethod
    def _mock_empty_scope_rules(mocker) -> None:
        mocker.patch(
            "flows.sitemap_flow.ProjectUrlScopeRuleRepository.find_by_project",
            return_value=[],
        )

    def test_sitemap_flow_defers_pdf_discovery_until_pdf_processing(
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
            return_value=_project(project_id=project_id, max_urls=2),
        )
        self._mock_empty_scope_rules(mocker)
        mocker.patch(
            "flows.sitemap_flow._fetch_sitemap_entries",
            return_value=sitemap_entries,
        )
        mock_upsert = mocker.patch(
            "flows.sitemap_flow.URLRepository.upsert",
            side_effect=lambda **kwargs: SimpleNamespace(url=kwargs["url"]),
        )
        discover_pdfs = mocker.patch(
            "flows.sitemap_flow.UrlDiscoveryService.discover_pdf_links_for_pages",
            return_value={},
        )

        metrics = sitemap_flow.fn(
            project_id=project_id,
            sitemap_url="https://example.com/sitemap.xml",
            seed_url="https://example.com",
            process_pdfs=False,
        )

        assert mock_upsert.call_count == 2
        assert mock_upsert.call_args_list[0].kwargs["url"] == "https://example.com/page-0/"
        assert mock_upsert.call_args_list[1].kwargs["url"] == "https://example.com/page-1/"
        discover_pdfs.assert_not_called()
        assert "discovered_pdf_count" not in metrics

    def test_sitemap_fallback_disables_pdf_discovery(
        self,
        mocker,
    ) -> None:
        fake_session = mocker.Mock()
        project_id = uuid4()
        mocker.patch(
            "flows.sitemap_flow.get_session",
            return_value=_session_context(fake_session),
        )
        mocker.patch(
            "flows.sitemap_flow.ProjectRepository.find_by_id",
            return_value=_project(project_id=project_id),
        )
        self._mock_empty_scope_rules(mocker)
        mocker.patch(
            "flows.sitemap_flow._fetch_sitemap_entries",
            return_value=[],
        )
        mocker.patch(
            "flows.sitemap_flow.URLRepository.upsert",
            side_effect=lambda **kwargs: SimpleNamespace(url=kwargs["url"]),
        )
        discovery_service_type = mocker.patch("flows.sitemap_flow.UrlDiscoveryService")
        discovery_service_type.return_value.discover_without_sitemap.return_value = [
            SimpleNamespace(url="https://example.com/", lastmod=None)
        ]

        metrics = sitemap_flow.fn(
            project_id=project_id,
            sitemap_url="",
            seed_url="https://example.com",
            process_pdfs=False,
        )

        assert (
            discovery_service_type.return_value.discover_without_sitemap.call_args.kwargs[
                "discover_pdf_links"
            ]
            is False
        )
        assert "discovered_pdf_count" not in metrics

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
            return_value=_project(
                project_id=project_id,
                include_path_prefixes=("/studium", "/international", "/beratung-und-service"),
                exclude_path_prefixes=("/international/private-area", "/news"),
            ),
        )
        self._mock_empty_scope_rules(mocker)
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
            {"url": "https://www.uni-bamberg.de/forschung/", "lastmod": None},
            {"url": "https://www.uni-bamberg.de/studium/bewerbung/", "lastmod": None},
            {"url": "https://www.uni-bamberg.de/studium/master/", "lastmod": None},
        ]

        mocker.patch(
            "flows.sitemap_flow.get_session",
            return_value=_session_context(fake_session),
        )
        mocker.patch(
            "flows.sitemap_flow.ProjectRepository.find_by_id",
            return_value=_project(
                project_id=project_id,
                domain="www.uni-bamberg.de",
                include_path_prefixes=("/studium",),
            ),
        )
        self._mock_empty_scope_rules(mocker)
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
            sitemap_url="https://www.uni-bamberg.de/sitemap.xml",
            seed_url="https://www.uni-bamberg.de",
            max_discovered_urls=2,
        )

        assert mock_upsert.call_count == 2
        assert (
            mock_upsert.call_args_list[0].kwargs["url"]
            == "https://www.uni-bamberg.de/studium/bewerbung/"
        )
        assert (
            mock_upsert.call_args_list[1].kwargs["url"]
            == "https://www.uni-bamberg.de/studium/master/"
        )


def _project(
    *,
    project_id,
    domain: str = "example.com",
    include_path_prefixes: tuple[str, ...] = ("/",),
    exclude_path_prefixes: tuple[str, ...] = (),
    max_urls: int = 200,
) -> SimpleNamespace:
    return SimpleNamespace(
        id=project_id,
        domain=domain,
        base_url=f"https://{domain}",
        website_url=f"https://{domain}",
        sitemap_url=f"https://{domain}/sitemap.xml",
        allowed_hosts=[domain],
        include_path_prefixes=list(include_path_prefixes),
        exclude_path_prefixes=list(exclude_path_prefixes),
        max_urls=max_urls,
        max_depth=4,
        max_pdfs=10,
        max_pdfs_per_page=3,
        respect_robots_txt=False,
        request_timeout=10,
        retry_count=2,
        concurrency_limit=5,
    )
