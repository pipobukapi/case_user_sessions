from datetime import datetime, timedelta

from case_user_sessions.analytics import (
    get_average_session_count,
    get_daily_session_count,
    get_session_duration,
    get_time_to_conversion,
)
from case_user_sessions.models import PageVisit, Session

START = datetime(2023, 5, 6, 20, 43, 45)

# Build test visits from offsets relative to a fixed session start.
def make_session(*visits):
    return Session("user0", START, 1200, tuple(
        PageVisit(page, START + timedelta(seconds=seconds))
        for page, seconds in visits
    ))

# Conversion metrics must exclude sessions without a target action.
def test_time_to_conversion():
    sessions = [make_session(("page0", 10), ("conversion", 100)),
                make_session(("conversion", 200)),
                make_session(("page0", 20))]
    assert get_time_to_conversion(sessions) == 150.0

# Deliberately reverse conversion timestamps to verify earliest-event selection.
def test_first_conversion():
    assert get_time_to_conversion([
        make_session(("conversion", 200), ("conversion", 50))
    ]) == 50.0

def test_no_conversion():
    assert get_time_to_conversion([make_session(("page0", 20))]) == 0.0

def test_empty_sessions():
    assert get_time_to_conversion([]) == 0.0

def test_rounding():
    result = get_time_to_conversion([
        make_session(("conversion", 1)),
        make_session(("conversion", 2)),
        make_session(("conversion", 2)),
    ])
    assert result == 1.67
    assert isinstance(result, float)

def test_immediate_conversion():
    assert get_time_to_conversion([
        make_session(("conversion", 0)), make_session(("conversion", 10))
    ]) == 5.0

def test_session_duration():
    sessions = [Session("user0", START, 100, ()),
                Session("user0", START, 200, ()),
                Session("user1", START, 300, ())]
    result = get_session_duration(sessions)
    assert result == 200.0
    assert isinstance(result, float)

def test_session_duration_empty():
    assert get_session_duration([]) == 0.0

def test_session_duration_zero():
    assert get_session_duration([Session("user0", START, 0, ())]) == 0.0

def test_session_duration_rounding():
    sessions = [Session("user0", START, n, ()) for n in (1, 2, 2)]
    assert get_session_duration(sessions) == 1.67

# A short visit interval must not replace the recorded session duration.
def test_session_duration_uses_recorded_duration():
    session = Session("user0", START, 1200, (
        PageVisit("conversion", START + timedelta(seconds=10)),
    ))
    assert get_session_duration([session]) == 1200.0

# Seven sessions distributed over four distinct user-days yield 1.75.
def test_daily_session_count():
    next_day = START + timedelta(days=1)
    sessions = [Session("user0", START, 10, ()) for _ in range(2)]
    sessions += [Session("user0", next_day, 10, ())]
    sessions += [Session("user1", START, 10, ()) for _ in range(3)]
    sessions += [Session("user1", next_day, 10, ())]
    result = get_daily_session_count(sessions)
    assert result == 1.75
    assert isinstance(result, float)

def test_daily_session_count_empty():
    assert get_daily_session_count([]) == 0.0

def test_daily_session_count_same_day_different_users():
    sessions = [Session(user, START, 10, ()) for user in ("user0", "user1")]
    assert get_daily_session_count(sessions) == 1.0

def test_daily_session_count_rounding():
    sessions = [Session("user0", START + timedelta(days=i), 10, ())
                for i in (0, 0, 1, 2)]
    assert get_daily_session_count(sessions) == 1.33

# A visit after midnight must not change the session start date.
def test_daily_session_count_uses_start_date():
    before_midnight = datetime(2023, 5, 6, 23, 59)
    after_midnight = before_midnight + timedelta(minutes=2)
    sessions = [Session("user0", before_midnight, 180, (
        PageVisit("page0", after_midnight),
    )), Session("user0", after_midnight, 10, ())]
    assert get_daily_session_count(sessions) == 1.0

# Repeated sessions by the same user must share one denominator entry.
def test_average_session_count():
    sessions = [Session(user, START, 10, ()) for user in
                ("user0", "user0", "user0", "user1", "user1")]
    result = get_average_session_count(sessions)
    assert result == 2.5
    assert isinstance(result, float)

def test_average_session_count_empty():
    assert get_average_session_count([]) == 0.0

def test_average_session_count_single_user():
    sessions = [Session("user0", START + timedelta(days=i), 10, ())
                for i in range(3)]
    assert get_average_session_count(sessions) == 3.0

def test_average_session_count_unique_users():
    sessions = [Session(f"user{i}", START, 10, ()) for i in range(4)]
    assert get_average_session_count(sessions) == 1.0

def test_average_session_count_rounding():
    sessions = [Session(user, START, 10, ()) for user in
                ("user0", "user0", "user1", "user2")]
    assert get_average_session_count(sessions) == 1.33
