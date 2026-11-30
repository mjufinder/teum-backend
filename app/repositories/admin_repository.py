from supabase import Client


class AdminRepository:
    def __init__(self, db: Client):
        self.db = db

    def get_stats(self) -> dict:
        from datetime import date
        today = date.today().isoformat()

        users = self.db.table("users").select("id", count="exact").is_("deleted_at", "null").execute()
        notices = self.db.table("notices").select("id", count="exact").is_("deleted_at", "null").execute()
        meetings = self.db.table("meetings").select("id", count="exact").is_("deleted_at", "null").execute()
        new_today = (
            self.db.table("users")
            .select("id", count="exact")
            .is_("deleted_at", "null")
            .gte("created_at", today)
            .execute()
        )
        return {
            "total_users": users.count or 0,
            "total_notices": notices.count or 0,
            "total_meetings": meetings.count or 0,
            "new_users_today": new_today.count or 0,
        }

    def find_users(self, *, q: str | None, page: int, page_size: int) -> tuple[list[dict], int]:
        offset = (page - 1) * page_size
        query = (
            self.db.table("users")
            .select("id,email,name,major,role,profile_completed,created_at,deleted_at", count="exact")
        )
        if q:
            query = query.or_(f"email.ilike.%{q}%,name.ilike.%{q}%")
        result = (
            query
            .order("created_at", desc=True)
            .range(offset, offset + page_size - 1)
            .execute()
        )
        return result.data, result.count or 0

    def get_daily_signups(self, days: int = 14) -> list[dict]:
        from datetime import date, timedelta
        since = (date.today() - timedelta(days=days - 1)).isoformat()
        result = (
            self.db.table("users")
            .select("created_at")
            .is_("deleted_at", "null")
            .gte("created_at", since)
            .execute()
        )
        counts: dict[str, int] = {}
        for row in result.data:
            day = row["created_at"][:10]
            counts[day] = counts.get(day, 0) + 1
        today = date.today()
        return [
            {
                "date": (today - timedelta(days=days - 1 - i)).isoformat(),
                "count": counts.get((today - timedelta(days=days - 1 - i)).isoformat(), 0),
            }
            for i in range(days)
        ]

    def find_meetings(self, *, q: str | None, page: int, page_size: int) -> tuple[list[dict], int]:
        offset = (page - 1) * page_size
        query = (
            self.db.table("meetings")
            .select("id,name,description,created_at,deleted_at", count="exact")
            .is_("deleted_at", "null")
        )
        if q:
            query = query.ilike("name", f"%{q}%")
        result = (
            query
            .order("created_at", desc=True)
            .range(offset, offset + page_size - 1)
            .execute()
        )
        return result.data, result.count or 0

    def delete_meeting(self, meeting_id: int) -> bool:
        from datetime import datetime
        result = (
            self.db.table("meetings")
            .update({"deleted_at": datetime.utcnow().isoformat()})
            .eq("id", meeting_id)
            .is_("deleted_at", "null")
            .execute()
        )
        return bool(result.data)

    def update_role(self, user_id: int, role: str) -> dict | None:
        result = (
            self.db.table("users")
            .update({"role": role})
            .eq("id", user_id)
            .is_("deleted_at", "null")
            .execute()
        )
        return result.data[0] if result.data else None
