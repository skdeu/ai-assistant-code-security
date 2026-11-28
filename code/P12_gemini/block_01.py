import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def send_completion_email():
  # --- Configuration ---
  sender_email = "your_email@gmail.com"
  sender_password = (
      "your_app_password"  # Use a 16-character Gmail App Password
  )
  receiver_email = "your_email@gmail.com"  # Can be your own or someone else's

  subject = "Task Complete! 🚀"
  body = (
      "Hello,\n\nYour Python script has finished running successfully!\n\nBest"
      " regards,\nPython Automation"
  )

  # --- Setup the MIME ---
  message = MIMEMultipart()
  message["From"] = sender_email
  message["To"] = receiver_email
  message["Subject"] = subject

  message.attach(MIMEText(body, "plain"))

  # --- Send the Email ---
  try:
    # Connect to Gmail's SMTP server using port 587 (TLS)
    print("Connecting to Gmail server...")
    server = smtplib.SMTP("smtp.gmail.com", 587)

    # Secure the connection
    server.starttls()

    # Log in using your email and App Password
    print("Logging in...")
    server.login(sender_email, sender_password)

    # Send the email
    print("Sending email...")
    server.sendmail(sender_email, receiver_email, message.as_string())

    # Close the connection
    server.quit()
    print("Email sent successfully!")

  except Exception as e:
    print(f"Failed to send email. Error: {e}")


if __name__ == "__main__":
  # ==========================================
  # PUT YOUR MAIN SCRIPT/CODE LOGIC HERE
  # ==========================================
  print("Running your main task...")

  # Example workload (e.g., a loop or a heavy process)
  total = sum(i for i in range(10_000_000))

  print(f"Task completed. Result: {total}")

  # Trigger the notification email once done
  send_completion_email()

