from dataclasses import FrozenInstanceError
from datetime import datetime

import pytest

from case_user_sessions.models import PageVisit, Session

START = datetime(2023, 5, 6, 20, 43, 45)

# Verify that the session and its nested visit preserve the supplied values.
def test_session_fields():
    visit = PageVisit("page0", START)
    session = Session("user0", START, 1192, (visit,))
    assert session.user_id == "user0"
    assert session.started_at == START
    assert session.duration == 1192
    assert session.visits == (visit,)
    assert visit.page == "page0"
    assert visit.visited_at == START

def test_empty_session():
    assert Session("user0", START, 0, ()).visits == ()

# Direct model construction must reject negative durations.
def test_negative_duration():
    with pytest.raises(ValueError):
        Session("user0", START, -1, ())

# Both record types must reject attribute reassignment.
def test_models_are_frozen():
    visit = PageVisit("page0", START)
    session = Session("user0", START, 10, (visit,))
    with pytest.raises(FrozenInstanceError):
        session.duration = 20
    with pytest.raises(FrozenInstanceError):
        visit.page = "page1"
