import os
import smtplib
import socket
import traceback
from datetime import datetime
from email.message import EmailMessage
from functools import wraps

# --- Configuration -----------------------------------------------------------
# Your Gmail address and a Gmail App Password (not your normal password).
GMAIL_ADDRESS = os.environ.get("GMAIL_ADDRESS", "your.email@gmail.com")
GMAIL_APP_PASSWORD = os.environ.get("GMAIL_APP_PASSWORD", "").replace(" ", "")
# Where the notification goes. Defaults to your own Gmail address.
NOTIFY_TO = os.environ.get("NOTIFY_TO", GMAIL_ADDRESS)


def send_email(subject: str, body: str) -> None:
    """Send an email through Gmail's SMTP server."""
    if not GMAIL_APP_PASSWORD:
        raise RuntimeError("GMAIL_APP_PASSWORD is not set.")

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = GMAIL_ADDRESS
    msg["To"] = NOTIFY_TO
    msg.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as server:
        server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
        server.send_message(msg)


def notify_when_done(func):
    """Decorator that emails you when the wrapped function finishes or crashes."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = datetime.now()
        host = socket.gethostname()
        script = os.path.basename(__file__)

        try:
            result = func(*args, **kwargs)
        except Exception:
            elapsed = datetime.now() - start
            error_text = traceback.format_exc()
            body = (
                f"Script '{script}' FAILED on {host}.\n\n"
                f"Started:  {start:%Y-%m-%d %H:%M:%S}\n"
                f"Finished: {datetime.now():%Y-%m-%d %H:%M:%S}\n"
                f"Elapsed:  {elapsed}\n\n"
                f"Traceback:\n{error_text}"
            )
            try:
                send_email(f"[FAILED] {script} on {host}", body)
                print("Failure notification email sent.")
            except Exception as mail_err:
                print(f"Could not send failure email: {mail_err}")
            raise  # Re-raise so the error still shows in the terminal

        elapsed = datetime.now() - start
        body = (
            f"Script '{script}' finished successfully on {host}.\n\n"
            f"Started:  {start:%Y-%m-%d %H:%M:%S}\n"
            f"Finished: {datetime.now():%Y-%m-%d %H:%M:%S}\n"
            f"Elapsed:  {elapsed}\n"
        )
        try:
            send_email(f"[DONE] {script} on {host}", body)
            print("Completion notification email sent.")
        except Exception as mail_err:
            print(f"Could not send completion email: {mail_err}")
        return result

    return wrapper


# --- Your actual work goes here ----------------------------------------------
@notify_when_done
def main():
    # Replace this with your real code.
    print("Running my task...")
    total = sum(i * i for i in range(10_000_000))
    print(f"Result: {total}")


if __name__ == "__main__":
    main()
