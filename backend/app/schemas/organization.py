from pydantic import BaseModel, Field, ConfigDict

from app.models.organization import OrgRole
from app.schemas.auth import UserRead


class OrganizationCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    slug: str = Field(min_length=1, max_length=255, pattern=r"^[a-z0-9-]+$")


class OrganizationRead(BaseModel):
    id: int
    name: str
    slug: str

    model_config = ConfigDict(from_attributes=True)


class MembershipRead(BaseModel):
    id: int
    role: OrgRole
    user: UserRead
    internal_notes: str | None = None

    model_config = ConfigDict(from_attributes=True)


class MemberInvite(BaseModel):
    email: str
    role: OrgRole = OrgRole.MEMBER


class MemberRoleUpdate(BaseModel):
    role: OrgRole
