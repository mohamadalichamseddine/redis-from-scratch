# Use this script to run the unit tests LOCALLY.
# Arguments are passed on to pytest, ex: run_tests.ps1 -k rpush

uv run --quiet -m pytest @args
