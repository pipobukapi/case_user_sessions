from collections.abc import Sequence
from .models import Session

def get_time_to_conversion(sessions: Sequence[Session]) -> float:
    raise NotImplementedError

def get_session_duration(sessions: Sequence[Session]) -> float:
    raise NotImplementedError

def get_daily_session_count(sessions: Sequence[Session]) -> float:
    raise NotImplementedError

def get_average_session_count(sessions: Sequence[Session]) -> float:
    raise NotImplementedError
