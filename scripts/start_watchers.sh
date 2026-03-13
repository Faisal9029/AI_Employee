#!/bin/bash
cd "$(dirname "$0")"
echo "Starting Gmail Watcher..."
python3 gmail_watcher.py &
echo "Starting WhatsApp Watcher..."
python3 whatsapp_watcher.py &
echo "All watchers started."
