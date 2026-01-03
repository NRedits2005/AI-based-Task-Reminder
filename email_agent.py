import smtplib
from email.message import EmailMessage

SENDER_EMAIL = "naveenmadhan86@gmail.com"
APP_PASSWORD = "ogngqjmpejydmlda"

def send_email(receiver, subject, body):
    msg = EmailMessage()
    msg["From"] = SENDER_EMAIL
    msg["To"] = receiver
    msg["Subject"] = subject
    msg.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.send_message(msg)
