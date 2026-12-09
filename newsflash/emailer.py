from __future__ import annotations

import json
import os
import smtplib
import sys
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

from apscheduler.schedulers.blocking import BlockingScheduler


def send_test_email() -> None:
    required = ("SMTP_HOST", "EMAIL_FROM", "EMAIL_TO")
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise ValueError(f"Missing email settings: {', '.join(missing)}")
    message = EmailMessage()
    message["Subject"] = "NewsFlash scheduled test"
    message["From"] = os.environ["EMAIL_FROM"]
    message["To"] = os.environ["EMAIL_TO"]
    message.set_content("This is a scheduled test notification from NewsFlash.")
    port = int(os.getenv("SMTP_PORT", "587"))
    with smtplib.SMTP(os.environ["SMTP_HOST"], port, timeout=20) as server:
        server.starttls()
        username = os.getenv("SMTP_USERNAME")
        password = os.getenv("SMTP_PASSWORD")
        if username:
            server.login(username, password or "")
        server.send_message(message)


def run_logged_email() -> None:
    log_path = Path(os.getenv("EMAIL_LOG_PATH", "logs/email-executions.jsonl"))
    log_path.parent.mkdir(parents=True, exist_ok=True)
    record = {"time": datetime.now().astimezone().isoformat()}
    try:
        send_test_email()
        record["status"] = "sent"
    except Exception as error:
        record.update(status="failed", error=str(error))
        with log_path.open("a", encoding="utf-8") as log:
            log.write(json.dumps(record) + "\n")
        print(f"Email execution failed: {error}", file=sys.stderr)
        raise
    with log_path.open("a", encoding="utf-8") as log:
        log.write(json.dumps(record) + "\n")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        run_logged_email()
        return
    scheduler = BlockingScheduler()
    scheduler.add_job(
        run_logged_email,
        "cron",
        hour=int(os.getenv("EMAIL_TEST_HOUR", "9")),
        minute=int(os.getenv("EMAIL_TEST_MINUTE", "0")),
    )
    print("Email test scheduler started; Ctrl+C to stop.")
    scheduler.start()


if __name__ == "__main__":
    main()
