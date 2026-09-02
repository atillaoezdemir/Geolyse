from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from services.api.src.benchmarks.schemas import (
    BenchmarkClusterAnalyticsDto,
    BenchmarkClusterDto,
    BenchmarkClusterListDto,
    BenchmarkClusterMemberDto,
    BenchmarkLeaderboardItemDto,
    BenchmarkPresetTemplateDto,
)


def test_list_presets(client, mocker) -> None:
    mocker.patch(
        "services.api.src.benchmarks.router.list_benchmark_presets",
        return_value=[
            BenchmarkPresetTemplateDto(
                preset_key="bavaria_cs",
                title="Bavaria Computer Science Benchmark",
                description="Comparison of CS degree programs across Bavarian universities",
                category="Computer Science",
                suggested_projects=[],
            )
        ],
    )
    response = client.get("/benchmarks/presets")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["preset_key"] == "bavaria_cs"


def test_list_clusters(client, mocker) -> None:
    cluster_id = uuid4()
    mocker.patch(
        "services.api.src.benchmarks.router.list_benchmark_clusters",
        return_value=BenchmarkClusterListDto(
            clusters=[
                BenchmarkClusterDto(
                    id=cluster_id,
                    name="Test Cluster",
                    description="A test cluster",
                    preset_key="bavaria_cs",
                    members=[],
                    created_at=datetime.now(timezone.utc),
                    updated_at=datetime.now(timezone.utc),
                )
            ],
            total_count=1,
        ),
    )
    response = client.get("/benchmarks/")
    assert response.status_code == 200
    data = response.json()
    assert data["total_count"] == 1
    assert data["clusters"][0]["id"] == str(cluster_id)


def test_create_cluster(client, mocker) -> None:
    cluster_id = uuid4()
    proj_id = uuid4()
    mocker.patch(
        "services.api.src.benchmarks.router.create_benchmark_cluster",
        return_value=BenchmarkClusterDto(
            id=cluster_id,
            name="New Cluster",
            preset_key="bavaria_cs",
            members=[
                BenchmarkClusterMemberDto(
                    project_id=proj_id,
                    name="THWS",
                    domain="fiw.thws.de",
                    website_url="https://fiw.thws.de",
                    role="primary",
                    sort_order=0,
                )
            ],
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        ),
    )
    response = client.post(
        "/benchmarks/",
        json={"name": "New Cluster", "preset_key": "bavaria_cs", "projects": []},
    )
    assert response.status_code == 201
    assert response.json()["name"] == "New Cluster"
    assert len(response.json()["members"]) == 1


def test_get_cluster_analytics(client, mocker) -> None:
    cluster_id = uuid4()
    mocker.patch(
        "services.api.src.benchmarks.router.get_benchmark_analytics",
        return_value=BenchmarkClusterAnalyticsDto(
            cluster_id=str(cluster_id),
            name="Analytics Cluster",
            leaderboard=[
                BenchmarkLeaderboardItemDto(
                    project_id=str(uuid4()),
                    name="THWS",
                    domain="fiw.thws.de",
                    website_url="https://fiw.thws.de",
                    role="primary",
                    sort_order=0,
                    overall_score=78.5,
                    star_rating=3.9,
                    total_pages=15,
                    status="completed",
                )
            ],
            radar_overlay=[],
            category_benchmarks=[],
            page_duels=[],
        ),
    )
    response = client.get(f"/benchmarks/{cluster_id}/analytics")
    assert response.status_code == 200
    assert response.json()["name"] == "Analytics Cluster"
    assert len(response.json()["leaderboard"]) == 1
    assert response.json()["leaderboard"][0]["overall_score"] == 78.5
