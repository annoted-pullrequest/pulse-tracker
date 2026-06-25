"""
Task business logic: CRUD, pagination/filtering, and status-transition rules.
"""
from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.models.organization import Membership
from app.models.task import VALID_STATUS_TRANSITIONS, Task, TaskStatus
from app.schemas.task import TaskCreate, TaskUpdate
from app.services.project_service import get_project_or_404


async def _assert_assignee_is_org_member(
    db: AsyncSession, organization_id: int, assignee_id: int
) -> None:
    result = await db.execute(
        select(Membership).where(
            Membership.organization_id == organization_id, Membership.user_id == assignee_id
        )
    )
    if result.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Assignee must be a member of the organization",
        )


async def _next_task_number(db: AsyncSession, project_id: int) -> int:
    result = await db.execute(
        select(func.max(Task.task_number)).where(Task.project_id == project_id)
    )
    current_max = result.scalar()
    return (current_max or 0) + 1


async def create_task(
    db: AsyncSession,
    organization_id: int,
    project_id: int,
    payload: TaskCreate,
    created_by_id: int,
) -> Task:
    await get_project_or_404(db, organization_id, project_id)

    if payload.assignee_id is not None:
        await _assert_assignee_is_org_member(db, organization_id, payload.assignee_id)

    task_number = await _next_task_number(db, project_id)

    task = Task(
        project_id=project_id,
        task_number=task_number,
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        assignee_id=payload.assignee_id,
        created_by_id=created_by_id,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task, attribute_names=["assignee"])
    return task


async def list_tasks(
    db: AsyncSession,
    organization_id: int,
    project_id: int,
    page: int,
    page_size: int,
    status_filter: TaskStatus | None = None,
    assignee_id: int | None = None,
) -> tuple[list[Task], int]:
    await get_project_or_404(db, organization_id, project_id)

    page_size = min(page_size, settings.MAX_PAGE_SIZE)
    page = max(page, 1)

    base_query = select(Task).where(Task.project_id == project_id)
    count_query = select(func.count()).select_from(Task).where(Task.project_id == project_id)

    if status_filter is not None:
        base_query = base_query.where(Task.status == status_filter)
        count_query = count_query.where(Task.status == status_filter)

    if assignee_id is not None:
        base_query = base_query.where(Task.assignee_id == assignee_id)
        count_query = count_query.where(Task.assignee_id == assignee_id)

    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    paged_query = (
        base_query.options(selectinload(Task.assignee))
        .order_by(Task.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(paged_query)
    tasks = list(result.scalars().all())

    return tasks, total


async def get_task_or_404(
    db: AsyncSession, organization_id: int, project_id: int, task_id: int
) -> Task:
    await get_project_or_404(db, organization_id, project_id)

    result = await db.execute(
        select(Task)
        .where(Task.id == task_id)
        .options(selectinload(Task.assignee))
    )
    task = result.scalar_one_or_none()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


async def update_task(
    db: AsyncSession,
    organization_id: int,
    project_id: int,
    task_id: int,
    payload: TaskUpdate,
) -> Task:
    task = await get_task_or_404(db, organization_id, project_id, task_id)

    update_data = payload.model_dump(exclude_unset=True)

    if "assignee_id" in update_data and update_data["assignee_id"] is not None:
        await _assert_assignee_is_org_member(db, organization_id, update_data["assignee_id"])

    for field, value in update_data.items():
        setattr(task, field, value)

    await db.commit()
    await db.refresh(task, attribute_names=["assignee"])
    return task


async def update_task_status(
    db: AsyncSession,
    organization_id: int,
    project_id: int,
    task_id: int,
    new_status: TaskStatus,
) -> Task:
    task = await get_task_or_404(db, organization_id, project_id, task_id)

    allowed_next_statuses = VALID_STATUS_TRANSITIONS.get(task.status, set())
    if new_status not in allowed_next_statuses and new_status != task.status:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Cannot transition task from '{task.status.value}' to "
                f"'{new_status.value}'"
            ),
        )

    task.status = new_status
    await db.commit()
    await db.refresh(task, attribute_names=["assignee"])
    return task


async def delete_task(
    db: AsyncSession, organization_id: int, project_id: int, task_id: int
) -> None:
    task = await get_task_or_404(db, organization_id, project_id, task_id)
    await db.delete(task)
    await db.commit()


async def bulk_create_tasks(
    db: AsyncSession,
    organization_id: int,
    project_id: int,
    tasks_data: list[TaskCreate],
    created_by_id: int,
) -> list[Task]:
    await get_project_or_404(db, organization_id, project_id)

    created = []
    for data in tasks_data:
        task_number = await _next_task_number(db, project_id)
        task = Task(
            project_id=project_id,
            task_number=task_number,
            title=data.title,
            description=data.description,
            priority=data.priority,
            assignee_id=data.assignee_id,
            created_by_id=created_by_id,
        )
        db.add(task)
        created.append(task)

    await db.commit()
    for task in created:
        await db.refresh(task, attribute_names=["assignee"])
    return created