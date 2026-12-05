import csv
import json
import sys

import pytest

from case_user_sessions.__main__ import main

def test_cli_output(tmp_path, monkeypatch, capsys):
    # Create an isolated input file with known metric values.
    path = tmp_path / "sessions.csv"
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["user_id", "session"])
        writer.writerow(["u1", json.dumps([
            "2023-05-06 10:00:00", 120,
            [["conversion", "2023-05-06 10:01:00"]],
        ])])
    # Simulate command-line arguments without starting a separate process.
    monkeypatch.setattr(sys, "argv", ["case_user_sessions", "--path", str(path)])
    main()
    # Capture stdout and verify the formatted metric values.
    output = capsys.readouterr().out
    assert "Time to conversion:           60.00 sec" in output
    assert "Average session duration:     120.00 sec" in output
    assert "Daily sessions per user:      1.00" in output
    assert "Average sessions per user:    1.00" in output

# Verify argparse rejects missing required arguments with exit code 2.
def test_cli_missing_path(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["case_user_sessions"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2
    assert "--path" in capsys.readouterr().err

# File loading failures should use the application error exit code.
def test_cli_missing_file(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["case_user_sessions", "--path", str(tmp_path / "missing.csv")])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 1
    assert "Error:" in capsys.readouterr().err

# Help should exit successfully without requiring a dataset.
def test_cli_help(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["case_user_sessions", "--help"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 0
    assert "--path" in capsys.readouterr().out
