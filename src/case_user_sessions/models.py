from dataclasses import dataclass
from datetime import datetime

# A page identifier paired with the timestamp of its visit.
@dataclass(frozen=True)
class PageVisit:
    page: str
    visited_at: datetime


# An immutable session record with its associated page visits.
@dataclass(frozen=True)
class Session:
    user_id: str
    started_at: datetime
    duration: int
    visits: tuple[PageVisit, ...]

    def __post_init__(self) -> None:
        # Enforce the duration constraint even for directly constructed sessions.
        if self.duration < 0:
            raise ValueError("Session duration cannot be negative")
