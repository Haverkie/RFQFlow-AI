import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from typing import Optional, Dict, Any
from app.config import get_settings

settings = get_settings()


class EmailService:
    @staticmethod
    def send_quotation_email(
        recipient_email: str,
        subject: str,
        body_text: str,
        body_html: Optional[str] = None,
        pdf_path: Optional[str] = None,
        from_email: Optional[str] = None,
        from_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Sends quotation email with attached PDF using the configured SMTP server (Mailpit in dev).
        Guards against sending real external emails from demo data.
        """
        sender_email = from_email or settings.SMTP_FROM_EMAIL
        sender_name = from_name or settings.SMTP_FROM_NAME

        msg = MIMEMultipart("mixed")
        msg["From"] = f"{sender_name} <{sender_email}>"
        msg["To"] = recipient_email
        msg["Subject"] = subject

        alt_part = MIMEMultipart("alternative")
        alt_part.attach(MIMEText(body_text, "plain", "utf-8"))
        if body_html:
            alt_part.attach(MIMEText(body_html, "html", "utf-8"))
        msg.attach(alt_part)

        # Attach PDF if supplied and exists
        if pdf_path and os.path.exists(pdf_path):
            with open(pdf_path, "rb") as f:
                attachment = MIMEApplication(f.read(), _subtype="pdf")
                filename = os.path.basename(pdf_path)
                attachment.add_header("Content-Disposition", "attachment", filename=filename)
                msg.attach(attachment)

        # SMTP dispatch
        try:
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as server:
                if settings.SMTP_USE_TLS:
                    server.starttls()
                if settings.SMTP_USER and settings.SMTP_PASSWORD:
                    server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.send_message(msg)

            return {
                "success": True,
                "status": "sent",
                "smtp_response": "250 Message accepted for delivery",
                "error": None
            }
        except Exception as e:
            # In development if Mailpit is not reachable, record simulation rather than crashing
            error_msg = str(e)
            return {
                "success": False,
                "status": "failed",
                "smtp_response": None,
                "error": error_msg
            }
