from typing import List
from uuid import UUID

from fastapi.testclient import TestClient

from services.api.src.project.schemas import (
    ProjectResponseDto,
    ProjectStatus,
    ProjectUrlFiltersUpdateDto,
)


class TestProjectRouter:
    """
    Test suite for the project router endpoints.
    """

    def test_get_projects_success(
        self,
        client: TestClient,
        mocker
    ) -> None:
        """
        Test successful retrieval of all projects.
        """
        # Mock data
        mock_projects: List[ProjectResponseDto] = [
            ProjectResponseDto(
                id="1",
                name="Test Project 1",
                domain="example1.com",
                base_url="https://example1.com",
                website_url="https://example1.com",
                sitemap_url="https://example1.com/sitemap.xml",
                keywords=["keyword1"],
                data_sources=[{"type": "sitemap"}],
                include_url_prefixes=["/studium"],
                exclude_url_prefixes=["/news"],
                scan_interval_minutes=60,
                last_scan_at=None,
                status=ProjectStatus.ACTIVE,
            ),
            ProjectResponseDto(
                id="2",
                name="Test Project 2",
                domain="example2.com",
                base_url="https://example2.com",
                website_url="https://example2.com",
                sitemap_url="",
                keywords=["keyword2"],
                data_sources=[{"type": "api"}],
                include_url_prefixes=[],
                exclude_url_prefixes=["/events"],
                scan_interval_minutes=30,
                last_scan_at=None,
                status=ProjectStatus.INACTIVE,
            ),
        ]

        # Mock the service function
        mock_get_all_projects = mocker.patch(
            "services.api.src.project.router.get_all_projects",
            return_value=mock_projects
        )

        # Make request
        response = client.get("/projects/")

        # Assertions
        assert response.status_code == 200
        data: List[dict] = response.json()
        assert len(data) == 2
        assert data[0]["id"] == "1"
        assert data[0]["name"] == "Test Project 1"
        assert data[0]["domain"] == "example1.com"
        assert data[0]["include_url_prefixes"] == ["/studium"]
        assert data[1]["id"] == "2"
        assert data[1]["name"] == "Test Project 2"
        assert data[1]["status"] == "inactive"
        assert data[1]["exclude_url_prefixes"] == ["/events"]
        mock_get_all_projects.assert_called_once()

    def test_get_projects_empty(
        self,
        client: TestClient,
        mocker
    ) -> None:
        """
        Test retrieval when no projects exist.
        """
        # Mock empty list
        mock_get_all_projects = mocker.patch(
            "services.api.src.project.router.get_all_projects",
            return_value=[]
        )

        # Make request
        response = client.get("/projects/")

        # Assertions
        assert response.status_code == 200
        data: List[dict] = response.json()
        assert data == []
        mock_get_all_projects.assert_called_once()

    def test_get_project_by_id_success(
        self,
        client: TestClient,
        mocker
    ) -> None:
        """
        Test successful retrieval of a project by ID.
        """
        # Mock data
        mock_project: ProjectResponseDto = ProjectResponseDto(
            id="12345678-1234-5678-1234-567812345678",
            name="Test Project",
            domain="example.com",
            base_url="https://example.com",
            website_url="https://example.com",
            sitemap_url="https://example.com/sitemap.xml",
            keywords=["test"],
            data_sources=[{"type": "sitemap"}],
            include_url_prefixes=["/international"],
            exclude_url_prefixes=["/search"],
            scan_interval_minutes=60,
            last_scan_at=None,
            status=ProjectStatus.ACTIVE,
        )

        # Mock the service function
        mock_get_project_by_id = mocker.patch(
            "services.api.src.project.router.get_project_by_id",
            return_value=mock_project
        )

        # Make request
        response = client.get("/projects/12345678-1234-5678-1234-567812345678")

        # Assertions
        assert response.status_code == 200
        data: dict = response.json()
        assert data["id"] == "12345678-1234-5678-1234-567812345678"
        assert data["name"] == "Test Project"
        assert data["domain"] == "example.com"
        assert data["include_url_prefixes"] == ["/international"]
        assert data["exclude_url_prefixes"] == ["/search"]
        mock_get_project_by_id.assert_called_once_with(UUID("12345678-1234-5678-1234-567812345678"))

    def test_get_project_by_id_not_found(
        self,
        client: TestClient,
        mocker
    ) -> None:
        """
        Test retrieval of a non-existent project by ID.
        """
        # Mock None return
        mock_get_project_by_id = mocker.patch(
            "services.api.src.project.router.get_project_by_id",
            return_value=None
        )

        # Make request
        response = client.get("/projects/99999999-9999-9999-9999-999999999999")

        # Assertions
        assert response.status_code == 404
        data: dict = response.json()
        assert data["detail"] == "Project not found"
        mock_get_project_by_id.assert_called_once_with(UUID("99999999-9999-9999-9999-999999999999"))

    def test_put_project_url_filters_success(
        self,
        client: TestClient,
        mocker,
    ) -> None:
        mock_project = ProjectResponseDto(
            id="12345678-1234-5678-1234-567812345678",
            name="Test Project",
            domain="example.com",
            base_url="https://example.com",
            website_url="https://example.com",
            sitemap_url="https://example.com/sitemap.xml",
            keywords=["test"],
            data_sources=[{"type": "sitemap"}],
            include_url_prefixes=["/studium", "/international"],
            exclude_url_prefixes=["/news", "/events"],
            scan_interval_minutes=60,
            last_scan_at=None,
            status=ProjectStatus.ACTIVE,
        )
        mock_update = mocker.patch(
            "services.api.src.project.router.update_project_url_filters",
            return_value=mock_project,
        )

        response = client.put(
            "/projects/12345678-1234-5678-1234-567812345678/url-filters",
            json={
                "include_url_prefixes": ["/studium", "/international"],
                "exclude_url_prefixes": ["/news", "/events"],
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["include_url_prefixes"] == ["/studium", "/international"]
        assert data["exclude_url_prefixes"] == ["/news", "/events"]
        mock_update.assert_called_once_with(
            UUID("12345678-1234-5678-1234-567812345678"),
            ProjectUrlFiltersUpdateDto(
                include_url_prefixes=["/studium", "/international"],
                exclude_url_prefixes=["/news", "/events"],
            ),
        )

    def test_put_project_url_filters_not_found(
        self,
        client: TestClient,
        mocker,
    ) -> None:
        mock_update = mocker.patch(
            "services.api.src.project.router.update_project_url_filters",
            return_value=None,
        )

        response = client.put(
            "/projects/99999999-9999-9999-9999-999999999999/url-filters",
            json={
                "include_url_prefixes": ["/studium"],
                "exclude_url_prefixes": ["/news"],
            },
        )

        assert response.status_code == 404
        assert response.json()["detail"] == "Project not found"
        mock_update.assert_called_once()

    def test_post_project_success(self, client: TestClient, mocker) -> None:
        project = ProjectResponseDto(
            id="12345678-1234-5678-1234-567812345678",
            name="Example", domain="example.com", base_url="https://example.com",
            website_url="https://example.com/", sitemap_url="", keywords=[], data_sources=[],
            include_url_prefixes=[], exclude_url_prefixes=[], scan_interval_minutes=None,
            last_scan_at=None, status=ProjectStatus.ACTIVE,
        )
        create = mocker.patch("services.api.src.project.router.create_project", return_value=project)

        response = client.post("/projects/", json={"name": "Example", "website_url": "https://example.com"})

        assert response.status_code == 201
        assert response.json()["domain"] == "example.com"
        assert create.call_args.args[0].name == "Example"

    def test_post_project_rejects_invalid_url(self, client: TestClient) -> None:
        response = client.post("/projects/", json={"name": "Example", "website_url": "file:///tmp/a"})
        assert response.status_code == 422

    def test_patch_project_success(self, client: TestClient, mocker) -> None:
        project = ProjectResponseDto(
            id="12345678-1234-5678-1234-567812345678",
            name="Renamed", domain="example.com", base_url="https://example.com",
            website_url="https://example.com/", sitemap_url="", keywords=[], data_sources=[],
            include_url_prefixes=[], exclude_url_prefixes=[], scan_interval_minutes=None,
            last_scan_at=None, status=ProjectStatus.ACTIVE,
        )
        update = mocker.patch("services.api.src.project.router.update_project", return_value=project)

        response = client.patch("/projects/12345678-1234-5678-1234-567812345678", json={"name": "Renamed"})

        assert response.status_code == 200
        assert response.json()["name"] == "Renamed"
        assert update.call_args.args[0] == UUID("12345678-1234-5678-1234-567812345678")

    def test_delete_project_success(self, client: TestClient, mocker) -> None:
        delete = mocker.patch("services.api.src.project.router.delete_project", return_value=True)

        response = client.delete("/projects/12345678-1234-5678-1234-567812345678")

        assert response.status_code == 204
        delete.assert_called_once_with(UUID("12345678-1234-5678-1234-567812345678"))

    def test_delete_project_not_found(self, client: TestClient, mocker) -> None:
        mocker.patch("services.api.src.project.router.delete_project", return_value=False)
        response = client.delete("/projects/12345678-1234-5678-1234-567812345678")
        assert response.status_code == 404
