from fastapi import APIRouter, Depends, HTTPException, Path, Query

from app.api.deps import get_admin_repository, require_service_admin
from app.domain.user import User
from app.repositories.admin_repository import AdminRepository
from app.schemas.admin import (
    AdminMeetingListOut,
    AdminMeetingOut,
    AdminRoleUpdateRequest,
    AdminStatsOut,
    AdminUserListOut,
    AdminUserOut,
    DailySignup,
)

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStatsOut, summary="대시보드 통계")
def get_stats(
    _admin: User = Depends(require_service_admin),
    repo: AdminRepository = Depends(get_admin_repository),
) -> AdminStatsOut:
    stats = repo.get_stats()
    return AdminStatsOut(**stats)


@router.get("/users", response_model=AdminUserListOut, summary="전체 유저 목록")
def list_users(
    q: str | None = Query(None, description="이름·이메일 검색어"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _admin: User = Depends(require_service_admin),
    repo: AdminRepository = Depends(get_admin_repository),
) -> AdminUserListOut:
    rows, total = repo.find_users(q=q, page=page, page_size=page_size)
    return AdminUserListOut(
        items=[AdminUserOut(
            user_id=r["id"], email=r.get("email"), name=r["name"],
            major=r.get("major"), role=r.get("role", "USER"),
            profile_completed=r["profile_completed"],
            created_at=r["created_at"], deleted_at=r.get("deleted_at"),
        ) for r in rows],
        total=total, page=page, page_size=page_size,
    )


@router.get("/stats/signups", response_model=list[DailySignup], summary="일별 가입자 수 (최근 N일)")
def get_daily_signups(
    days: int = Query(14, ge=7, le=90),
    _admin: User = Depends(require_service_admin),
    repo: AdminRepository = Depends(get_admin_repository),
) -> list[DailySignup]:
    return [DailySignup(**row) for row in repo.get_daily_signups(days)]


@router.get("/meetings", response_model=AdminMeetingListOut, summary="전체 모임 목록")
def list_meetings(
    q: str | None = Query(None, description="모임명 검색어"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _admin: User = Depends(require_service_admin),
    repo: AdminRepository = Depends(get_admin_repository),
) -> AdminMeetingListOut:
    rows, total = repo.find_meetings(q=q, page=page, page_size=page_size)
    return AdminMeetingListOut(
        items=[AdminMeetingOut(
            meeting_id=r["id"], name=r["name"],
            description=r.get("description"), created_at=r["created_at"],
        ) for r in rows],
        total=total, page=page, page_size=page_size,
    )


@router.delete("/meetings/{meeting_id}", status_code=204, summary="모임 삭제 (관리자)")
def delete_meeting(
    meeting_id: int = Path(..., ge=1),
    _admin: User = Depends(require_service_admin),
    repo: AdminRepository = Depends(get_admin_repository),
) -> None:
    if not repo.delete_meeting(meeting_id):
        raise HTTPException(status_code=404, detail="모임을 찾을 수 없습니다.")


@router.patch("/users/{user_id}/role", response_model=AdminUserOut, summary="유저 역할 변경")
def update_user_role(
    payload: AdminRoleUpdateRequest,
    user_id: int = Path(..., ge=1),
    admin: User = Depends(require_service_admin),
    repo: AdminRepository = Depends(get_admin_repository),
) -> AdminUserOut:
    if admin.user_id == user_id:
        raise HTTPException(status_code=400, detail="본인의 역할은 변경할 수 없습니다.")
    row = repo.update_role(user_id, payload.role)
    if row is None:
        raise HTTPException(status_code=404, detail="유저를 찾을 수 없습니다.")
    return AdminUserOut(
        user_id=row["id"], email=row.get("email"), name=row["name"],
        major=row.get("major"), role=row.get("role", "USER"),
        profile_completed=row["profile_completed"],
        created_at=row["created_at"], deleted_at=row.get("deleted_at"),
    )
