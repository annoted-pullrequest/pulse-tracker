"""
Declarative base for all SQLAlchemy ORM models.
"""
from datetime import datetime

from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base class providing common columns for all tables.
    
    All ORM models should inherit from this class to ensure consistent
    table naming and metadata across the application.
    """

    pass


class TimestampMixin:
    """Adds created_at / updated_at columns, managed by the database.
    
    - created_at: Set automatically when a record is created
    - updated_at: Updated automatically whenever a record is modified
    Both timestamps use timezone-aware datetime objects.
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
