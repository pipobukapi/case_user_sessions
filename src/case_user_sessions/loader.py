import csv
import json
from datetime import datetime
from pathlib import Path

from .models import PageVisit, Session

def _parse_session(user_id: str, raw: str) -> Session:
    if not isinstance(user_id, str) or not user_id.strip():
        raise ValueError('Missing user_id')
    # Decode the positional JSON array before validating its structure.
    data = json.loads(raw)
    if not isinstance(data, list) or len(data) != 3:
        raise ValueError('Session must contain three elements')

    started_at, duration, visits = data
    if not isinstance(started_at, str):
        raise ValueError('Session start must be a datetime string')
    # Reject booleans as well as negative or non-integer durations.
    if type(duration) is not int or duration < 0:
        raise ValueError('Duration must be a non-negative integer')
    if not isinstance(visits, list):
        raise ValueError('Visits must be a list')

    # Convert each visit into a typed record while preserving its original order.
    parsed_visits = []
    for visit in visits:
        if (not isinstance(visit, list) or len(visit) != 2
                or not all(isinstance(value, str) for value in visit)
                or not visit[0].strip()):
            raise ValueError('Invalid page visit')
        page, visited_at = visit
        parsed_visits.append(PageVisit(page, datetime.fromisoformat(visited_at)))

    # Store visits as a tuple to keep the session data immutable.
    return Session(user_id, datetime.fromisoformat(started_at),
                   duration, tuple(parsed_visits))

def load_sessions(path: str | Path) -> list[Session]:
    sessions = []
    # Accept UTF-8 files with or without a BOM and preserve CSV newline handling.
    with open(path, encoding='utf-8-sig', newline='') as file:
        reader = csv.DictReader(file, strict=True)
        try:
            # Check required columns before processing any data rows.
            if not {'user_id', 'session'}.issubset(reader.fieldnames or []):
                raise ValueError('CSV must contain user_id and session columns')
            for row in reader:
                try:
                    if None in row or row['session'] is None:
                        raise ValueError('Invalid CSV row')
                    sessions.append(_parse_session(row['user_id'], row['session']))
                # Attach the CSV line number to parsing and validation errors.
                except ValueError as exc:
                    raise ValueError(f'CSV line {reader.line_num}: {exc}') from exc
        except csv.Error as exc:
            raise ValueError(f'CSV line {reader.line_num}: {exc}') from exc
    return sessions
