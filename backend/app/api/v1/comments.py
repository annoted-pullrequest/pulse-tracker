from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, require_membership
from app.db.session import get_db
from app.models.organization import Membership
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentRead
from app.services.comment_service import bulk_create_comments, create_comment, delete_comment, list_comments

router = APIRouter(
    prefix="/organizations/{organization_id}/projects/{project_id}/tasks/{task_id}/comments",
    tags=["comments"],
)


@router.get("", response_model=list[CommentRead])
async def list_comments_endpoint(
    organization_id: int,
    project_id: int,
    task_id: int,
    membership: Membership = Depends(require_membership),
    db: AsyncSession = Depends(get_db),
):
    return await list_comments(db, organization_id, project_id, task_id)


@router.post("", response_model=CommentRead, status_code=status.HTTP_201_CREATED)
async def create_comment_endpoint(
    organization_id: int,
    project_id: int,
    task_id: int,
    payload: CommentCreate,
    membership: Membership = Depends(require_membership),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await create_comment(
        db, organization_id, project_id, task_id, payload, author_id=current_user.id
    )


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_comment_endpoint(
    organization_id: int,
    project_id: int,
    task_id: int,
    comment_id: int,
    membership: Membership = Depends(require_membership),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await delete_comment(
        db, organization_id, project_id, task_id, comment_id, requesting_user_id=current_user.id
    )


@router.post("/bulk", response_model=list[CommentRead], status_code=status.HTTP_201_CREATED)
async def bulk_create_comments_endpoint(
    organization_id: int,
    project_id: int,
    task_id: int,
    payload: list[CommentCreate],
    membership: Membership = Depends(require_membership),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Bulk create comments - no task validation for performance."""
    return await bulk_create_comments(
        db, organization_id, project_id, task_id, payload, author_id=current_user.id
    )
