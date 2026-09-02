from __future__ import annotations


from packages.core.db.repositories.BenchmarkClusterRepository import BenchmarkClusterRepository
from packages.core.db.repositories.ProjectRepository import ProjectRepository


class TestBenchmarkClusterRepository:
    def test_create_and_list_clusters(self, db_session) -> None:
        p1 = ProjectRepository.create(
            session=db_session,
            name="University A",
            domain="uni-a.edu",
            base_url="https://uni-a.edu",
        )
        p2 = ProjectRepository.create(
            session=db_session,
            name="University B",
            domain="uni-b.edu",
            base_url="https://uni-b.edu",
        )

        cluster = BenchmarkClusterRepository.create_cluster(
            session=db_session,
            name="Bavaria Test Benchmark",
            description="Test cluster description",
            preset_key="bavaria_cs",
            project_configs=[
                {"project_id": p1.id, "role": "primary", "sort_order": 0},
                {"project_id": p2.id, "role": "competitor", "sort_order": 1},
            ],
        )

        assert cluster.id is not None
        assert cluster.name == "Bavaria Test Benchmark"
        assert len(cluster.projects) == 2

        clusters = BenchmarkClusterRepository.list_clusters(db_session)
        assert len(clusters) >= 1
        found = next((c for c in clusters if c.id == cluster.id), None)
        assert found is not None
        assert len(found.projects) == 2

    def test_add_and_remove_project(self, db_session) -> None:
        p1 = ProjectRepository.create(
            session=db_session,
            name="Single Uni",
            domain="single-uni.edu",
            base_url="https://single-uni.edu",
        )
        p2 = ProjectRepository.create(
            session=db_session,
            name="Competitor Uni",
            domain="comp-uni.edu",
            base_url="https://comp-uni.edu",
        )

        cluster = BenchmarkClusterRepository.create_cluster(
            session=db_session,
            name="Dynamic Cluster",
            project_configs=[{"project_id": p1.id, "role": "primary"}],
        )

        # Add p2
        BenchmarkClusterRepository.add_project(
            session=db_session,
            cluster_id=cluster.id,
            project_id=p2.id,
            role="competitor",
            sort_order=1,
        )

        updated = BenchmarkClusterRepository.get_cluster_by_id(db_session, cluster.id)
        assert updated is not None
        assert len(updated.projects) == 2

        # Remove p2
        removed = BenchmarkClusterRepository.remove_project(db_session, cluster.id, p2.id)
        assert removed is True

        reloaded = BenchmarkClusterRepository.get_cluster_by_id(db_session, cluster.id)
        assert reloaded is not None
        assert len(reloaded.projects) == 1
