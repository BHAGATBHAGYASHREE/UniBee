"""Create local admin credentials once without writing them to logs."""

from pathlib import Path
import secrets, os

env = Path(".env")
if not env.exists():
    with open(os.open(env, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w") as stream:
        stream.write(
            Path(".env.example")
            .read_text()
            .replace("ADMIN_PASSWORD=", "ADMIN_PASSWORD=" + secrets.token_urlsafe(24))
        )
    print("Local admin password created in .env")
else:
    print("Using existing .env")
