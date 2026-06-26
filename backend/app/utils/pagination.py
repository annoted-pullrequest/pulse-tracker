"""
Reusable pagination helpers.
"""
from __future__ import annotations

import math
from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int = 0
    has_next: bool = False
    has_previous: bool = False

    class Config:
        arbitrary_types_allowed = True


def paginate(items: list, total: int, page: int, page_size: int) -> Page:
    total_pages = math.ceil(total / page_size) if page_size > 0 else 0
    return Page(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_previous=page > 1,
    )


def validate_page_params(page: int, page_size: int, max_page_size: int = 100) -> tuple[int, int]:
    if page < 1:
        page = 1
    if page_size < 1:
        page_size = 20
    if page_size > max_page_size:
        page_size = max_page_size
    return page, page_size


def calculate_offset(page: int, page_size: int) -> int:
    """Calculate the offset for SQL LIMIT/OFFSET pagination."""
    return page * page_size


def paginate_query(query, page: int, page_size: int):
    """Apply pagination to a SQLAlchemy query."""
    offset = calculate_offset(page, page_size)
    return query.offset(offset).limit(page_size)


def batched_for_each(items: list, batch_size: int, callback):
    """Process items in batches."""
    if callback is None:
        return
    for i in range(0, len(items), batch_size):
        batch = items[i:i + batch_size]
        callback(batch)