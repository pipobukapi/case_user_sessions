import argparse
from pathlib import Path

from .analytics import (
    get_average_session_count,
    get_daily_session_count,
    get_session_duration,
    get_time_to_conversion,
)
from .loader import load_sessions

def main() -> None:
    # Define the required input file argument and automatic help output.
    parser = argparse.ArgumentParser(description="User Sessions Analytics")
    parser.add_argument("--path", type=Path, required=True, help="Path to CSV file")
    args = parser.parse_args()

    # Load the dataset once and reuse it for all four metrics.
    try:
        sessions = load_sessions(args.path)
        conversion = get_time_to_conversion(sessions)
        duration = get_session_duration(sessions)
        daily = get_daily_session_count(sessions)
        average = get_average_session_count(sessions)
    # Report input and processing errors through stderr with a nonzero exit code.
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(1, f"Error: {exc}\n")

    # Display all results using a consistent two-decimal format.
    print("User Sessions Analytics")
    print("-" * 44)
    print(f"Time to conversion:           {conversion:.2f} sec")
    print(f"Average session duration:     {duration:.2f} sec")
    print(f"Daily sessions per user:      {daily:.2f}")
    print(f"Average sessions per user:    {average:.2f}")
    print("-" * 44)

if __name__ == "__main__":
    main()
