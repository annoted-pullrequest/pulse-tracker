from pydantic import BaseModel, Field, ConfigDict


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    key: str = Field(min_length=1, max_length=10, pattern=r"^[A-Z0-9]+$")
    description: str | None = None


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    is_archived: bool | None = None


class ProjectRead(BaseModel):
    id: int
    organization_id: int
    name: str
    key: str
    description: str | None
    is_archived: bool

    model_config = ConfigDict(from_attributes=True)
