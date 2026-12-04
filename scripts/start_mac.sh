#!/bin/bash
# Compatible with the Bash 3.2 shipped on macOS. Installs runtime dependencies only.
set -euo pipefail

if [ "$#" -gt 1 ]; then
    printf '%s\n' 'Usage: bash scripts/start_mac.sh [port]'
    exit 2
fi

demo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$demo_root"
demo_port="${1:-5050}"
demo_python=""

for demo_candidate in python3.12 python3.13 python3.14 python3.15 python3; do
    if command -v "$demo_candidate" >/dev/null 2>&1 &&
        "$demo_candidate" -c 'import sys; sys.exit(sys.version_info < (3, 12))' 2>/dev/null; then
        demo_python="$demo_candidate"
        break
    fi
done

if [ -z "$demo_python" ]; then
    printf '%s\n' \
        'Python 3.12 or newer is needed.' \
        'Install a stable macOS version from https://www.python.org/downloads/macos/.' \
        'Reopen Terminal, return to this project folder, and run this command again.'
    exit 1
fi

if [ ! -x .venv/bin/python ]; then
    printf '%s\n' 'Creating a Python environment for this project...'
    "$demo_python" -m venv .venv
fi

if ! .venv/bin/python -c 'import sys; sys.exit(sys.version_info < (3, 12))'; then
    printf '%s\n' \
        'The existing .venv uses an older Python version.' \
        'Rename .venv to .venv-old in Finder, then run this command again.'
    exit 1
fi

printf '%s\n' 'Checking the required Python packages (first run needs internet)...'
.venv/bin/python -m pip --disable-pip-version-check install -r requirements.txt

printf '\n%s\n' \
    "Open http://127.0.0.1:${demo_port} in Safari or Chrome." \
    'Click Use fictional sample to test it without supplying data.' \
    'Keep this Terminal window open. Press Control + C to stop.'
exec .venv/bin/python -m reporting_demo --port "$demo_port"
