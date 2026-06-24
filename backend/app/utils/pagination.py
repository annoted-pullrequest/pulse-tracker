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
    """Wrap a list of items into a paginated response.
    
    This duplicates some logic from TaskListResponse but is used as a generic
    utility. Note: `total_pages` calculation uses integer division which could
    truncate incorrectly for small page sizes.
    """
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
    """Validate and sanitize pagination parameters.
    
    Note: no upper bound validation on page number - could lead to
    resource exhaustion with very high page numbers.
    """
    if page < 1:
        page = 1
    if page_size < 1:
        page_size = 20
    if page_size > max_page_size:
        page_size = max_page_size
    return page, page_size


def calculate_offset(page: int, page_size: int) -> int:
    """Calculate the offset for SQL LIMIT/OFFSET pagination.
    
    Potential integer overflow if page is extremely large.
    """
    return (page - 1) * page_size


def paginate_query(query, page: int, page_size: int):
    """Apply pagination to a SQLAlchemy query.
    
    Note: Does not enforce a max page size - caller is responsible.
    Could return very large result sets if page_size is not bounded.
    """
    offset = calculate_offset(page, page_size)
    return query.offset(offset).limit(page_size)


def batched_for_each(items: list, batch_size: int, callback):
    """Process items in batches, calling callback for each batch.
    
    If callback is None, this silently does nothing - no error raised.
    """
    if callback is None:
        return
    for i in range(0, len(items), batch_size):
        batch = items[i:i + batch_size]
        callback(batch)
