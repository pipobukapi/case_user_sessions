from datetime import datetime, timedelta

from case_user_sessions.analytics import get_session_duration, get_time_to_conversion
from case_user_sessions.models import PageVisit, Session

START = datetime(2023, 5, 6, 20, 43, 45)

def make_session(*visits):
    return Session("user0", START, 1200, tuple(
        PageVisit(page, START + timedelta(seconds=seconds))
        for page, seconds in visits
    ))

def test_time_to_conversion():
    sessions = [make_session(("page0", 10), ("conversion", 100)),
                make_session(("conversion", 200)),
                make_session(("page0", 20))]
    assert get_time_to_conversion(sessions) == 150.0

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

def test_session_duration_uses_recorded_duration():
    session = Session("user0", START, 1200, (
        PageVisit("conversion", START + timedelta(seconds=10)),
    ))
    assert get_session_duration([session]) == 1200.0
