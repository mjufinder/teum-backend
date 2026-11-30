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


class DailySignup(BaseModel):
    date: str
    count: int


class AdminMeetingOut(BaseModel):
    meeting_id: int
    name: str
    description: str | None
    created_at: datetime


class AdminMeetingListOut(BaseModel):
    items: list[AdminMeetingOut]
    total: int
    page: int
    page_size: int
