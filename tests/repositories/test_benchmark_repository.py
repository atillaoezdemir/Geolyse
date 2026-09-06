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

    def test_analytics_marks_missing_scores_as_not_evaluated(self, db_session) -> None:
        project = ProjectRepository.create(
            session=db_session,
            name="Unanalysed university",
            domain="unanalysed.example.edu",
            base_url="https://unanalysed.example.edu",
        )
        cluster = BenchmarkClusterRepository.create_cluster(
            session=db_session,
            name="Empty analysis benchmark",
            project_configs=[{"project_id": project.id, "role": "primary"}],
        )

        analytics = BenchmarkClusterRepository.get_cluster_comparative_analytics(db_session, cluster.id)
        project_id = str(project.id)

        assert all(criterion["scores"][project_id] is None for criterion in analytics["radar_overlay"])
        assert all(
            category["project_scores"][project_id] == {"score": None, "count": 0}
            for category in analytics["category_benchmarks"]
        )

    def test_member_scope_is_independent_from_shared_project(self, db_session) -> None:
        project = ProjectRepository.create(
            session=db_session,
            name="Scoped university",
            domain="scoped.example.edu",
            base_url="https://scoped.example.edu",
            website_url="https://scoped.example.edu",
            include_path_prefixes=["/global"],
            max_pdfs=10,
        )
        first = BenchmarkClusterRepository.create_cluster(
            session=db_session,
            name="Informatik", discipline="informatik",
            project_configs=[{"project_id": project.id, "role": "primary", "include_path_prefixes": ["/informatik"], "max_pdfs": 3}],
        )
        second = BenchmarkClusterRepository.create_cluster(
            session=db_session,
            name="E-Commerce", discipline="ecommerce",
            project_configs=[{"project_id": project.id, "role": "primary", "include_path_prefixes": ["/ecommerce"], "max_pdfs": 7}],
        )
        first_cluster = BenchmarkClusterRepository.get_cluster_by_id(db_session, first.id)
        second_cluster = BenchmarkClusterRepository.get_cluster_by_id(db_session, second.id)
        assert first_cluster is not None
        assert second_cluster is not None
        first_member = first_cluster.projects[0]
        second_member = second_cluster.projects[0]
        assert first_member.include_path_prefixes == ["/informatik"]
        assert second_member.include_path_prefixes == ["/ecommerce"]
        assert project.include_path_prefixes == ["/global"]
        assert project.max_pdfs == 10

    def test_analytics_with_evaluations_and_runs(self, db_session) -> None:
        from datetime import datetime, timezone
        from packages.core.db.models.PipelineRun import PipelineRun
        from packages.core.db.models.ProjectContentEvaluationRun import ProjectContentEvaluationRun
        from packages.core.db.models.PageContentEvaluationRun import PageContentEvaluationRun
        from packages.core.db.models.URL import URL

        p1 = ProjectRepository.create(
            session=db_session,
            name="University Alpha",
            domain="uni-alpha.edu",
            base_url="https://uni-alpha.edu",
        )
        p2 = ProjectRepository.create(
            session=db_session,
            name="University Beta",
            domain="uni-beta.edu",
            base_url="https://uni-beta.edu",
        )

        u1 = URL(project_id=p1.id, url="https://uni-alpha.edu/cs")
        u2 = URL(project_id=p1.id, url="https://uni-alpha.edu/math")
        u3 = URL(project_id=p2.id, url="https://uni-beta.edu/cs")
        db_session.add_all([u1, u2, u3])
        db_session.flush()

        now = datetime.now(timezone.utc)
        eval1 = ProjectContentEvaluationRun(
            project_id=p1.id,
            input_hash="hash_alpha",
            status="completed",
            provider="test",
            model="test",
            prompt_template="test",
            final_score=88.5,
            started_at=now,
            finished_at=now,
        )
        eval2 = ProjectContentEvaluationRun(
            project_id=p2.id,
            input_hash="hash_beta",
            status="completed",
            provider="test",
            model="test",
            prompt_template="test",
            final_score=75.0,
            started_at=now,
            finished_at=now,
        )
        pce1 = PageContentEvaluationRun(
            url_id=u1.id,
            project_id=p1.id,
            input_hash="hash_pce1",
            final_score=90.0,
            status="completed",
            provider="test",
            model="test",
            prompt_template="test",
            started_at=now,
        )
        pce2 = PageContentEvaluationRun(
            url_id=u3.id,
            project_id=p2.id,
            input_hash="hash_pce2",
            final_score=70.0,
            status="completed",
            provider="test",
            model="test",
            prompt_template="test",
            started_at=now,
        )
        from packages.core.pipeline_runs import PipelineRunStatus

        pipe1 = PipelineRun(
            pipeline_name="site-audit",
            project_id=p1.id,
            status=PipelineRunStatus.SUCCEEDED,
            estimated_cost=0.55,
        )
        db_session.add_all([eval1, eval2, pce1, pce2, pipe1])
        db_session.flush()

        cluster = BenchmarkClusterRepository.create_cluster(
            session=db_session,
            name="Alpha vs Beta Benchmark",
            project_configs=[
                {"project_id": p1.id, "role": "primary", "sort_order": 0},
                {"project_id": p2.id, "role": "competitor", "sort_order": 1},
            ],
        )

        analytics = BenchmarkClusterRepository.get_cluster_comparative_analytics(db_session, cluster.id)

        assert analytics["cluster_id"] == str(cluster.id)
        assert len(analytics["leaderboard"]) == 2

        top = analytics["leaderboard"][0]
        second = analytics["leaderboard"][1]

        assert top["project_id"] == str(p1.id)
        assert top["overall_score"] == 88.5
        assert top["star_rating"] == 4.4
        assert top["total_pages"] == 2
        assert top["status"] == "completed"
        assert top["estimated_cost"] == 0.55

        assert second["project_id"] == str(p2.id)
        assert second["overall_score"] == 75.0
        assert second["star_rating"] == 3.8
        assert second["total_pages"] == 1
        assert second["status"] == "completed"

        # Check page duels (automatically paired)
        assert len(analytics["page_duels"]) >= 1
        duel = analytics["page_duels"][0]
        assert duel["primary_page"]["score"] == 90.0
        assert duel["competitor_page"]["score"] == 70.0
        assert duel["winner"] == "primary"
