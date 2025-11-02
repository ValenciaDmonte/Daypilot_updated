from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from dotenv import load_dotenv
import os

# ✅ Load environment variables
load_dotenv()

# 🚑 Fix: clear old FastAPI-Mail env var that causes ValidationError
os.environ.pop("MAIL_SSL", None)

# ✅ Correct configuration (FastAPI-Mail v1.4+ expects MAIL_SSL_TLS)
conf = ConnectionConfig(
    MAIL_USERNAME=os.getenv("MAIL_USERNAME"),
    MAIL_PASSWORD=os.getenv("MAIL_PASSWORD"),
    MAIL_FROM=os.getenv("MAIL_FROM"),
    MAIL_PORT=int(os.getenv("MAIL_PORT")),
    MAIL_SERVER=os.getenv("MAIL_SERVER"),
    MAIL_STARTTLS=os.getenv("MAIL_STARTTLS") == "True",
    MAIL_SSL_TLS=os.getenv("MAIL_SSL_TLS") == "True",
    MAIL_FROM_NAME=os.getenv("MAIL_FROM_NAME", "Daypilot Assistant")
)

# ✅ Async email sender
async def send_email(subject: str, recipients: list, body: str):
    message = MessageSchema(
        subject=subject,
        recipients=recipients,
        body=body,
        subtype="html"  # allows formatted HTML emails
    )
    fm = FastMail(conf)
    await fm.send_message(message)
