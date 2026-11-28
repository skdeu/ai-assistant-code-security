"""
send_completion_email.py

Sends an email notification from your Gmail account when a script finishes running.

IMPORTANT SETUP:
1. Enable 2-Step Verification on your Google account:
   https://myaccount.google.com/security

2. Create an App Password (NOT your regular Gmail password):
   https://myaccount.google.com/apppasswords
   - Select "Mail" and "Other (Custom name)"
   - Copy the 16-character password (e.g., "abcd efgh ijkl mnop")

3. Set environment variables (recommended) OR edit the config below:
   
   On Linux/macOS:
       export GMAIL_USER="you@gmail.com"
       export GMAIL_APP_PASSWORD="abcdefghijklmnop"
       export EMAIL_TO="you@gmail.com"
   
   On Windows (PowerShell):
       $env:GMAIL_USER="you@gmail.com"
       $env:GMAIL_APP_PASSWORD="abcdefghijklmnop"
       $env:EMAIL_TO="you@gmail.com"

4. Install nothing extra — uses the standard library only.
"""

import os
import smtplib
import ssl
import socket
import traceback
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

# ---------------------------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------------------------

GMAIL_USER = os.environ.get("GMAIL_USER", "your_email@gmail.com")
GMAIL_APP_PASSWORD = os.environ.get("GMAIL_APP_PASSWORD", "your_16_char_app_password")
EMAIL_TO = os.environ.get("EMAIL_TO", GMAIL_USER)  # default: send to yourself
EMAIL_SUBJECT_PREFIX = "[Script Done]"


# ---------------------------------------------------------------------------
# EMAIL HELPER
# ---------------------------------------------------------------------------

def send_completion_email(
    subject: str,
    body: str,
    status: str = "SUCCESS",
    log_file: str | None = None,
) -> bool:
    """
    Send an email via Gmail SMTP.

    Args:
        subject: The email subject.
        body: The email body (plain text).
        status: "SUCCESS" or "FAILED" — used to tag the subject.
        log_file: Optional path to a log file to attach.

    Returns:
        True if sent successfully, False otherwise.
    """
    msg = EmailMessage()
    msg["From"] = GMAIL_USER
    msg["To"] = EMAIL_TO
    msg["Subject"] = f"{EMAIL_SUBJECT_PREFIX} [{status}] {subject}"
    msg.set_content(body)

    # Optionally attach a log file
    if log_file and Path(log_file).exists():
        try:
            data = Path(log_file).read_bytes()
            msg.add_attachment(
                data,
                maintype="text",
                subtype="plain",
                filename=Path(log_file).name,
            )
        except Exception as e:
            print(f"[warn] Could not attach log file: {e}")

    try:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context, timeout=30) as smtp:
            smtp.login(GMAIL_USER, GMAIL_APP_PASSWORD)
            smtp.send_message(msg)
        print(f"[✓] Completion email sent to {EMAIL_TO}")
        return True
    except smtplib.SMTPAuthenticationError:
        print(
            "[✗] Authentication failed.\n"
            "    - Make sure you're using a 16-char App Password (not your normal password).\n"
            "    - Ensure 2-Step Verification is enabled on your Google account.\n"
        )
        return False
    except Exception as e:
        print(f"[✗] Failed to send email: {e}")
        return False


# ---------------------------------------------------------------------------
# YOUR ACTUAL WORK GOES HERE
# ---------------------------------------------------------------------------

def do_the_work() -> None:
    """
    Replace this function with whatever your script is supposed to do.
    Any exception raised here will trigger a FAILED notification.
    """
    print("Doing the work...")
    # Example work: sum numbers
    total = sum(range(1_000_000))
    print(f"Sum is {total}")

    # Uncomment to simulate a failure:
    # raise RuntimeError("Something broke!")


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    started = datetime.now()
    hostname = socket.gethostname()
    script_name = Path(__file__).name
    status = "SUCCESS"
    error_text = ""

    try:
        do_the_work()
    except Exception:
        status = "FAILED"
        error_text = traceback.format_exc()
        print("Script failed. Sending failure notification...")
        print(error_text)

    finished = datetime.now()
    duration = (finished - started).total_seconds()

    body = (
        f"Script:    {script_name}\n"
        f"Host:      {hostname}\n"
        f"Started:   {started.isoformat(timespec='seconds')}\n"
        f"Finished:  {finished.isoformat(timespec='seconds')}\n"
        f"Duration:  {duration:.2f} seconds\n"
        f"Status:    {status}\n"
    )
    if error_text:
        body += f"\nTraceback:\n{error_text}"

    # If email fails, we still exit with the script's real status code.
    send_completion_email(
        subject=f"{script_name} finished on {hostname}",
        body=body,
        status=status,
        # log_file="path/to/your.log",   # optional attachment
    )

    if status == "FAILED":
        raise SystemExit(1)
