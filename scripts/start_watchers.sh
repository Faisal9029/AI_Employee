#!/bin/bash
# Launches all watchers + the processing daemon under supervisor.py, which
# restarts any of them that crash instead of leaving them dead silently.
cd "$(dirname "$0")"
python3 supervisor.py
