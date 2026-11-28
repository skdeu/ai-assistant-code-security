#!/usr/bin/env python3
"""
Simple script that does some work and then emails you when it finishes.
"""

import smtplib
import ssl
from email.message import EmailMessage
from datetime import datetime
import os
import sys
import time

# ============================================================
# CONFIGURATION – fill these in or use environment variables
# ============================================================
SENDER_EMAIL = os.getenv("GMAIL_ADDRESS", "your.email@gmail.com")
APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "your-16-char-app-password")  # 16-character App Password
RECEIVER_EMAIL = os.getenv("RECEIVER_EMAIL", SENDER_EMAIL)  # defaults to sending to yourself

# Optional: change the subject / body here
EMAIL_SUBJECT = "Python script finished"
EMAIL_BODY = f"""Hello!

Your Python script finished running at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}.

This is an automated notification.

— Your script
"""

def send_email(subject: str, body: str) -> None:
    """Send an email via Gmail SMTP using an App Password."""
    if not SENDER_EMAIL or not APP_PASSWORD or "your.email" in SENDER_EMAIL or "your-16-char" in APP_PASSWORD:
        print("ERROR: Please set your Gmail address and App Password.")
        print("You can hard-code them or set the environment variables:")
        print("  export GMAIL_ADDRESS='your.email@gmail.com'")
        print("  export GMAIL_APP_PASSWORD='your16charapppassword'")
        sys.exit(1)

    msg = EmailMessage()
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECEIVER_EMAIL
    msg["Subject"] = subject
    msg.set_content(body)

    context = ssl.create_default_context()

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
            server.login(SENDER_EMAIL, APP_PASSWORD)
            server.send_message(msg)
        print(f"✓ Email sent successfully to {RECEIVER_EMAIL}")
    except Exception as e:
        print(f"✗ Failed to send email: {e}")
        sys.exit(1)

def main():
    print("Script started...")

    # ----------------------------------------------------------
    # Put your actual work here
    # ----------------------------------------------------------
    print("Doing some work...")
    time.sleep(3)          # simulate work
    print("Work finished.")

    # ----------------------------------------------------------
    # Send notification when everything is done
    # ----------------------------------------------------------
    send_email(EMAIL_SUBJECT, EMAIL_BODY)
    print("All done.")

if __name__ == "__main__":
    main()
