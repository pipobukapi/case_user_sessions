import csv
import json
from datetime import datetime

import pytest

from case_user_sessions.loader import load_sessions
from case_user_sessions.models import PageVisit, Session

START = '2023-05-06 20:43:45'
VISIT = '2023-05-06 20:49:36'

# Generate isolated CSV fixtures with a UTF-8 BOM to exercise encoding support.
def write_csv(tmp_path, rows, header=('user_id', 'session')):
    path = tmp_path / 'sessions.csv'
    with path.open('w', encoding='utf-8-sig', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)
    return path

# Verify deserialization into typed records, including a session without visits.
def test_load_sessions(tmp_path):
    path = write_csv(tmp_path, [
        ('user0', json.dumps([START, 1192, [['page0', VISIT]]])),
        ('user0', json.dumps([START, 0, []])),
    ])
    assert load_sessions(path) == [
        Session('user0', datetime.fromisoformat(START), 1192,
                (PageVisit('page0', datetime.fromisoformat(VISIT)),)),
        Session('user0', datetime.fromisoformat(START), 0, ()),
    ]

def test_empty_dataset(tmp_path):
    assert load_sessions(write_csv(tmp_path, [])) == []

def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_sessions(tmp_path / 'missing.csv')

def test_missing_columns(tmp_path):
    with pytest.raises(ValueError, match='columns'):
        load_sessions(write_csv(tmp_path, [], ('user_id',)))

# Exercise malformed JSON, invalid shapes, dates and duration types.
@pytest.mark.parametrize('raw', [
    'invalid json', '{}', '[]',
    json.dumps(['invalid date', 10, []]),
    json.dumps([START, -1, []]),
    json.dumps([START, True, []]),
    json.dumps([START, 10, {}]),
    json.dumps([START, 10, [['page0']]]),
    json.dumps([START, 10, [['page0', 'invalid date']]]),
])
# Parsing errors must identify the offending CSV line.
def test_invalid_session(tmp_path, raw):
    with pytest.raises(ValueError, match='CSV line 2'):
        load_sessions(write_csv(tmp_path, [('user0', raw)]))

def test_missing_user(tmp_path):
    with pytest.raises(ValueError, match='CSV line 2'):
        load_sessions(write_csv(tmp_path, [('', json.dumps([START, 0, []]))]))
