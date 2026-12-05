from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True)
class PageVisit:
    page: str
    visited_at: datetime


@dataclass(frozen=True)
class Session:
    user_id: str
    started_at: datetime
    duration: int
    visits: tuple[PageVisit, ...]

    def __post_init__(self) -> None:
        if self.duration < 0:
            raise ValueError("Session duration cannot be negative")
