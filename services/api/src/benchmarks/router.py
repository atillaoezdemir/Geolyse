from __future__ import annotations

from typing import Any, List
from uuid import UUID

from fastapi import APIRouter, HTTPException, Response, status

from services.api.src.benchmarks.schemas import (
    BenchmarkClusterAnalyticsDto,
    BenchmarkClusterCreateDto,
    BenchmarkClusterDto,
    BenchmarkClusterListDto,
    BenchmarkPageMatchCreateDto,
    BenchmarkPresetTemplateDto,
)
from services.api.src.benchmarks.services import (
    create_benchmark_cluster,
    delete_benchmark_cluster,
    get_benchmark_analytics,
    get_benchmark_cluster,
    list_benchmark_clusters,
    list_benchmark_presets,
    save_cluster_page_match,
    trigger_cluster_pipeline_analysis,
)

router = APIRouter(prefix="/benchmarks", tags=["Benchmark Clusters"])


@router.get("/presets", response_model=List[BenchmarkPresetTemplateDto])
def get_presets() -> List[BenchmarkPresetTemplateDto]:
    return list_benchmark_presets()


@router.get("/", response_model=BenchmarkClusterListDto)
def list_clusters() -> BenchmarkClusterListDto:
    return list_benchmark_clusters()


@router.post("/", response_model=BenchmarkClusterDto, status_code=status.HTTP_201_CREATED)
def post_cluster(payload: BenchmarkClusterCreateDto) -> BenchmarkClusterDto:
    try:
        return create_benchmark_cluster(payload)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.get("/{cluster_id}", response_model=BenchmarkClusterDto)
def get_cluster(cluster_id: UUID) -> BenchmarkClusterDto:
    try:
        return get_benchmark_cluster(cluster_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.delete("/{cluster_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cluster_endpoint(cluster_id: UUID) -> Response:
    success = delete_benchmark_cluster(cluster_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Benchmark cluster not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)



@router.get("/{cluster_id}/analytics", response_model=BenchmarkClusterAnalyticsDto)
def get_cluster_analytics(cluster_id: UUID) -> BenchmarkClusterAnalyticsDto:
    try:
        return get_benchmark_analytics(cluster_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/{cluster_id}/trigger", response_model=List[dict[str, Any]])
def trigger_cluster_run(cluster_id: UUID) -> List[dict[str, Any]]:
    try:
        return trigger_cluster_pipeline_analysis(cluster_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/{cluster_id}/matches", response_model=dict[str, Any])
def save_page_match(cluster_id: UUID, payload: BenchmarkPageMatchCreateDto) -> dict[str, Any]:
    try:
        return save_cluster_page_match(cluster_id, payload)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
