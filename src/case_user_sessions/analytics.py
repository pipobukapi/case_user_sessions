from collections.abc import Sequence
from .models import Session

def get_time_to_conversion(sessions: Sequence[Session]) -> float:
    total = 0.0
    count = 0
    for session in sessions:
        first = min(
            (visit.visited_at for visit in session.visits
             if visit.page == "conversion"),
            default=None,
        )
        if first is not None:
            total += (first - session.started_at).total_seconds()
            count += 1
    return round(total / count, 2) if count else 0.0

def get_session_duration(sessions: Sequence[Session]) -> float:
    if not sessions:
        return 0.0
    return round(sum(session.duration for session in sessions) / len(sessions), 2)

def get_daily_session_count(sessions: Sequence[Session]) -> float:
    if not sessions:
        return 0.0
    active_days = {(session.user_id, session.started_at.date()) for session in sessions}
    return round(len(sessions) / len(active_days), 2)

def get_average_session_count(sessions: Sequence[Session]) -> float:
    if not sessions:
        return 0.0
    users = {session.user_id for session in sessions}
    return round(len(sessions) / len(users), 2)
