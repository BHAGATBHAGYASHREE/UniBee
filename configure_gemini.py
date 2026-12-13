"""Collect a Gemini key locally without placing it in command history or logs."""

import getpass
import os
import subprocess
import sys
from pathlib import Path
from dotenv import set_key

path = Path(__file__).resolve().with_name(".env")
if sys.platform == "darwin" and "--terminal" not in sys.argv:
    result = subprocess.run(
        [
            "osascript",
            "-e",
            """
    tell current application
        activate
        return text returned of (display dialog "Paste your Gemini API key from Google AI Studio. UniBee will save it in the local .env file." with title "UniBee" default answer "" with hidden answer buttons {"Cancel", "Save locally"} default button "Save locally" cancel button "Cancel")
    end tell""",
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode:
        sys.exit("Local dialog closed without saving.")
    value = result.stdout.strip()
else:
    value = getpass.getpass("Gemini API key: ").strip()
if len(value) < 20 or not value.isascii() or any(c.isspace() for c in value):
    sys.exit("Invalid entry. No change made.")
os.umask(0o077)
set_key(str(path), "GEMINI_API_KEY", value)
path.chmod(0o600)
print("Saved locally.")
