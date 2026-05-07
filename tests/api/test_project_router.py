from typing import List

from fastapi.testclient import TestClient

from services.api.src.project.schemas import ProjectResponseDto, ProjectStatus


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
                email="test1@example.com",
                website_url="https://example1.com",
                keywords=["keyword1"],
                data_sources=[{"type": "sitemap"}],
                scan_interval_minutes=60,
                last_scan_at=None,
                status=ProjectStatus.ACTIVE,
            ),
            ProjectResponseDto(
                id="2",
                name="Test Project 2",
                email="test2@example.com",
                website_url="https://example2.com",
                keywords=["keyword2"],
                data_sources=[{"type": "api"}],
                scan_interval_minutes=30,
                last_scan_at=None,
                status=ProjectStatus.PAUSED,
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
        assert data[1]["id"] == "2"
        assert data[1]["name"] == "Test Project 2"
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
            email="test@example.com",
            website_url="https://example.com",
            keywords=["test"],
            data_sources=[{"type": "sitemap"}],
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
        mock_get_project_by_id.assert_called_once_with("12345678-1234-5678-1234-567812345678")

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
        mock_get_project_by_id.assert_called_once_with("99999999-9999-9999-9999-999999999999")