#!/usr/bin/env bash
# Starts the Auto B-Roll Studio web app on http://localhost:8765 (macOS / Linux; Windows: start_app.ps1)
# (all in main: bash reads the whole file before it runs, so replacing this file mid-run changes nothing)
main() {
  cd "$(dirname "$0")" || return 1
  # Check the installed signed licence. Automatic updates are inactive until a real repository is configured.
  .venv/bin/python yta_license.py || return 1
  .venv/bin/python -m app.server
}
main "$@"; exit $?
