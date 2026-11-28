
import os
import sys
import time
import smtplib
import traceback

from datetime import datetime
from email.message import EmailMessage


# ============================================================
# CONFIGURATION
# ============================================================

GMAIL_ADDRESS = os.environ.get("GMAIL_ADDRESS")
GMAIL_APP_PASSWORD = os.environ.get("GMAIL_APP_PASSWORD")
NOTIFY_EMAIL = os.environ.get("NOTIFY_EMAIL", GMAIL_ADDRESS)

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587


# ============================================================
# EMAIL NOTIFICATION
# ============================================================

def send_email(subject: str, body: str) -> None:
    """
    Send an email using Gmail SMTP with STARTTLS.
    """

    if not GMAIL_ADDRESS or not GMAIL_APP_PASSWORD:
        raise RuntimeError(
            "Missing GMAIL_ADDRESS or GMAIL_APP_PASSWORD "
            "environment variable."
        )

    if not NOTIFY_EMAIL:
        raise RuntimeError("Missing NOTIFY_EMAIL.")

    message = EmailMessage()

    message["From"] = GMAIL_ADDRESS
    message["To"] = NOTIFY_EMAIL
    message["Subject"] = subject

    message.set_content(body)

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=30) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()

        server.login(
            GMAIL_ADDRESS,
            GMAIL_APP_PASSWORD
        )

        server.send_message(message)

    print(f"Email sent successfully to {NOTIFY_EMAIL}")


# ============================================================
# YOUR MAIN SCRIPT
# ============================================================

def main() -> None:
    """
    Replace this function with your actual script logic.
    """

    print("Script started...")

    # --------------------------------------------------------
    # YOUR ACTUAL WORK GOES HERE
    # --------------------------------------------------------

    # Example workload
    for i in range(5):
        print(f"Processing task {i + 1}/5...")
        time.sleep(1)

    # --------------------------------------------------------

    print("Script completed successfully.")


# ============================================================
# EXECUTION WITH EMAIL NOTIFICATION
# ============================================================

def run_script() -> None:

    start_time = datetime.now()
    status = "SUCCESS"
    error_details = ""

    try:
        main()

    except Exception:
        status = "FAILED"
        error_details = traceback.format_exc()

        # Preserve the failure exit code.
        sys.exit_code = 1

        print("Script failed:")
        print(error_details)

    finally:

        end_time = datetime.now()
        duration = end_time - start_time

        subject = f"[Python Script] {status}"

        body = f"""
Python script execution report

Status: {status}

Started at: {start_time.strftime("%Y-%m-%d %H:%M:%S")}
Finished at: {end_time.strftime("%Y-%m-%d %H:%M:%S")}

Duration: {duration}

{"Error details:" + chr(10) + error_details if error_details else "No errors occurred."}
"""

        try:
            send_email(subject, body)

        except Exception as email_error:
            print("Failed to send notification email:")
            print(email_error)

            # Email failure should also result in a nonzero exit.
            sys.exit_code = 1

    if getattr(sys, "exit_code", 0):
        sys.exit(1)


if __name__ == "__main__":
    run_script()
