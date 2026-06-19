from pydantic import BaseModel, Field, ConfigDict

from app.schemas.auth import UserRead


class CommentCreate(BaseModel):
    body: str = Field(min_length=1, max_length=10_000)


class CommentRead(BaseModel):
    id: int
    task_id: int
    body: str
    author: UserRead

    model_config = ConfigDict(from_attributes=True)
