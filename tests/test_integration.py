import csv
import json
from pathlib import Path
import subprocess
import sys

import pytest

from case_user_sessions.analytics import (
    get_average_session_count,
    get_daily_session_count,
    get_session_duration,
    get_time_to_conversion,
)
from case_user_sessions.loader import load_sessions

# Keep the metric order consistent with the expected result tuples.
METRICS = (
    get_time_to_conversion,
    get_session_duration,
    get_daily_session_count,
    get_average_session_count,
)
# Resolve the optional original dataset relative to the project root.
DATA_PATH = Path(__file__).resolve().parents[1] / 'data' / 'sessions.csv'

# Serialize sample sessions using the same CSV and JSON format as the input dataset.
def write_sessions(path, rows):
    with path.open('w', encoding='utf-8', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['user_id', 'session'])
        writer.writerows((user, json.dumps(session)) for user, session in rows)
    return path

# Cover repeated users, multiple dates, missing conversions and unordered visits.
@pytest.fixture
def sample_csv(tmp_path):
    return write_sessions(tmp_path / 'sessions.csv', [
        ('u1', ['2023-05-06 10:00:00', 120,
                [['conversion', '2023-05-06 10:01:00']]]),
        ('u1', ['2023-05-06 12:00:00', 180, []]),
        ('u1', ['2023-05-07 10:00:00', 300,
                [['conversion', '2023-05-07 10:03:00'],
                 ['conversion', '2023-05-07 10:02:00']]]),
        ('u2', ['2023-05-06 23:59:00', 120, []]),
    ])

# Exercise the real module entry point using the current Python interpreter.
def run_cli(path):
    return subprocess.run(
        [sys.executable, '-m', 'case_user_sessions', '--path', str(path)],
        capture_output=True, text=True, timeout=15,
    )

def test_csv_to_metrics(sample_csv):
    sessions = load_sessions(sample_csv)
    assert len(sessions) == 4
    results = tuple(metric(sessions) for metric in METRICS)
    assert results == (90.0, 180.0, 1.33, 2.0)
    assert all(type(result) is float for result in results)

def test_csv_to_cli(sample_csv):
    result = run_cli(sample_csv)
    assert result.returncode == 0, result.stderr
    assert result.stderr == ''
    assert 'Time to conversion:           90.00 sec' in result.stdout
    assert 'Average session duration:     180.00 sec' in result.stdout
    assert 'Daily sessions per user:      1.33' in result.stdout
    assert 'Average sessions per user:    2.00' in result.stdout

def test_empty_csv_to_metrics(tmp_path):
    sessions = load_sessions(write_sessions(tmp_path / 'empty.csv', []))
    assert tuple(metric(sessions) for metric in METRICS) == (0.0,) * 4

def test_invalid_csv_to_cli(tmp_path):
    path = tmp_path / 'invalid.csv'
    path.write_text('user_id,session\nu1,invalid-json\n', encoding='utf-8')
    result = run_cli(path)
    assert result.returncode == 1
    assert 'CSV line 2' in result.stderr
    assert result.stdout == ''

# Load the original dataset once for all parameterized reference checks.
@pytest.fixture(scope='module')
def original_sessions():
    if not DATA_PATH.is_file():
        pytest.skip('Original dataset missing: data/sessions.csv')
    return load_sessions(DATA_PATH)

# Compare each metric against its expected notebook result.
@pytest.mark.parametrize('metric,expected', [
    (get_time_to_conversion, 467.24),
    (get_session_duration, 901.35),
    (get_daily_session_count, 1.11),
    (get_average_session_count, 5.28),
])
def test_original_dataset(original_sessions, metric, expected):
    result = metric(original_sessions)
    assert type(result) is float
    assert result == expected
