from __future__ import annotations

from typing import Any, List
from uuid import UUID

from fastapi import APIRouter, HTTPException, Response, status

from services.api.src.benchmarks.schemas import (
    BenchmarkClusterAnalyticsDto,
    BenchmarkClusterCreateDto,
    BenchmarkClusterUpdateDto,
    BenchmarkClusterDto,
    BenchmarkClusterListDto,
    BenchmarkClusterMemberDto,
    BenchmarkMemberAddDto,
    BenchmarkMemberConfigUpdateDto,
    BenchmarkPageMatchCreateDto,
    BenchmarkPresetTemplateDto,
    BenchmarkPresetSaveDto,
    CurriculumMatrixResponseDto,
    CurriculumSignalDto,
    CurriculumSignalUpdateDto,
)
from services.api.src.benchmarks.services import (
    create_benchmark_cluster,
    add_benchmark_member,
    delete_benchmark_cluster,
    get_benchmark_analytics,
    get_benchmark_cluster,
    get_cluster_curriculum_matrix,
    list_benchmark_clusters,
    list_benchmark_presets,
    save_workspace_preset,
    delete_workspace_preset,
    update_workspace_preset,
    save_cluster_page_match,
    trigger_cluster_pipeline_analysis,
    update_benchmark_member_config,
    remove_benchmark_member,
    update_benchmark_cluster,
    update_cluster_curriculum_signal,
)

router = APIRouter(prefix="/benchmarks", tags=["Benchmark Clusters"])


@router.get("/presets", response_model=List[BenchmarkPresetTemplateDto])
def get_presets() -> List[BenchmarkPresetTemplateDto]:
    return list_benchmark_presets()


@router.post("/presets", response_model=BenchmarkPresetTemplateDto, status_code=status.HTTP_201_CREATED)
def post_workspace_preset(payload: BenchmarkPresetSaveDto) -> BenchmarkPresetTemplateDto:
    try:
        return save_workspace_preset(payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.put("/presets/{preset_id}", response_model=BenchmarkPresetTemplateDto)
def put_workspace_preset(preset_id: UUID, payload: BenchmarkPresetSaveDto) -> BenchmarkPresetTemplateDto:
    try:
        return update_workspace_preset(preset_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.delete("/presets/{preset_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workspace_preset_endpoint(preset_id: UUID) -> Response:
    if not delete_workspace_preset(preset_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace preset not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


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


@router.put("/{cluster_id}", response_model=BenchmarkClusterDto)
def put_cluster(cluster_id: UUID, payload: BenchmarkClusterUpdateDto) -> BenchmarkClusterDto:
    try:
        return update_benchmark_cluster(cluster_id, payload)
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


@router.put("/{cluster_id}/members/{project_id}/config", response_model=BenchmarkClusterMemberDto)
def update_cluster_member_config(
    cluster_id: UUID,
    project_id: UUID,
    payload: BenchmarkMemberConfigUpdateDto,
) -> BenchmarkClusterMemberDto:
    try:
        return update_benchmark_member_config(cluster_id, project_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.post("/{cluster_id}/members", response_model=BenchmarkClusterMemberDto, status_code=status.HTTP_201_CREATED)
def post_benchmark_member(
    cluster_id: UUID,
    payload: BenchmarkMemberAddDto,
) -> BenchmarkClusterMemberDto:
    try:
        return add_benchmark_member(cluster_id, payload.project_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.delete("/{cluster_id}/members/{project_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_benchmark_member(
    cluster_id: UUID,
    project_id: UUID,
) -> Response:
    try:
        removed = remove_benchmark_member(cluster_id, project_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    if not removed:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Benchmark member not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{cluster_id}/curriculum-matrix", response_model=CurriculumMatrixResponseDto)
def get_curriculum_matrix(
    cluster_id: UUID,
    discipline: str = "informatik",
) -> CurriculumMatrixResponseDto:
    try:
        return get_cluster_curriculum_matrix(cluster_id, discipline)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.put("/{cluster_id}/curriculum-matrix/{project_id}", response_model=CurriculumSignalDto)
def update_curriculum_signal(
    cluster_id: UUID,
    project_id: UUID,
    payload: CurriculumSignalUpdateDto,
    discipline: str = "informatik",
) -> CurriculumSignalDto:
    try:
        return update_cluster_curriculum_signal(cluster_id, project_id, discipline, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
