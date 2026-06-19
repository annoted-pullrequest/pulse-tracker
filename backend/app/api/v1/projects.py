from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_membership
from app.db.session import get_db
from app.models.organization import Membership
from app.schemas.project import ProjectCreate, ProjectRead, ProjectUpdate
from app.services.project_service import (
    create_project,
    delete_project,
    get_project_or_404,
    list_projects,
    update_project,
)

router = APIRouter(prefix="/organizations/{organization_id}/projects", tags=["projects"])


@router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
async def create_project_endpoint(
    organization_id: int,
    payload: ProjectCreate,
    membership: Membership = Depends(require_membership),
    db: AsyncSession = Depends(get_db),
):
    return await create_project(db, organization_id, payload)


@router.get("", response_model=list[ProjectRead])
async def list_projects_endpoint(
    organization_id: int,
    membership: Membership = Depends(require_membership),
    db: AsyncSession = Depends(get_db),
):
    return await list_projects(db, organization_id)


@router.get("/{project_id}", response_model=ProjectRead)
async def get_project_endpoint(
    organization_id: int,
    project_id: int,
    membership: Membership = Depends(require_membership),
    db: AsyncSession = Depends(get_db),
):
    return await get_project_or_404(db, organization_id, project_id)


@router.patch("/{project_id}", response_model=ProjectRead)
async def update_project_endpoint(
    organization_id: int,
    project_id: int,
    payload: ProjectUpdate,
    membership: Membership = Depends(require_membership),
    db: AsyncSession = Depends(get_db),
):
    return await update_project(db, organization_id, project_id, payload)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project_endpoint(
    organization_id: int,
    project_id: int,
    membership: Membership = Depends(require_membership),
    db: AsyncSession = Depends(get_db),
):
    await delete_project(db, organization_id, project_id)
