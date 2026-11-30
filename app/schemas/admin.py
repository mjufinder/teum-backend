from datetime import datetime

from pydantic import BaseModel, Field


class AdminStatsOut(BaseModel):
    total_users: int
    total_notices: int
    total_meetings: int
    new_users_today: int


class AdminUserOut(BaseModel):
    user_id: int
    email: str | None
    name: str
    major: str | None
    role: str
    profile_completed: bool
    created_at: datetime
    deleted_at: datetime | None


class AdminUserListOut(BaseModel):
    items: list[AdminUserOut]
    total: int
    page: int
    page_size: int


class AdminRoleUpdateRequest(BaseModel):
    role: str = Field(..., pattern="^(USER|ADMIN)$")
