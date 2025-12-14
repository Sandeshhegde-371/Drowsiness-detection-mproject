# email_alert.py
import smtplib
from email.mime.text import MIMEText

def send_email_alert(subject, body, to_email):
    from_email = "sandeshshegde371@gmail.com"  # Replace with your Gmail
    from_password = "qjop lyhl zatv ynmk"  # Replace with your 16-character App Password

    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = from_email
    msg['To'] = to_email

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(from_email, from_password)
            smtp.send_message(msg)
        print("✅ Email sent successfully!")
    except Exception as e:
        print("❌ Failed to send email:", e)
# Test code
if __name__ == "__main__":
    send_email_alert(
        subject="Test Alert",
        body="This is a test of the email alert system.",
        to_email="sandesh66622@gmail.com"
    )

