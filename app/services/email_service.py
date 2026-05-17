from __future__ import annotations

import os
import smtplib
from email.message import EmailMessage
from typing import Optional, Tuple

from ..config import Config


class EmailService:
    def __init__(self, config: type[Config] = Config) -> None:
        self.config = config
        self.email_user = os.getenv("EMAIL_USER", config.DEFAULT_FROM_EMAIL)
        self.email_password = os.getenv("EMAIL_PASSWORD", "")

    def send_lead_summary(self, lead: dict[str, str], pdf_bytes: bytes) -> Tuple[bool, Optional[str]]:
        recipient = (lead.get("email") or "").strip()
        if not recipient:
            return False, "Recipient email is missing."

        if not self.email_user:
            return False, "EMAIL_USER is not configured."

        message = EmailMessage()
        message["Subject"] = f"New lead intake: {lead.get('name', 'Unknown')}"
        message["From"] = self.email_user
        message["To"] = recipient
        message.set_content(self._build_body(lead))
        message.add_attachment(
            pdf_bytes,
            maintype="application",
            subtype="pdf",
            filename="lead-summary.pdf",
        )

        try:
            if self.config.MAIL_USE_SSL:
                with smtplib.SMTP_SSL(self.config.MAIL_SERVER, self.config.MAIL_PORT, timeout=10) as smtp:
                    if self.email_password:
                        smtp.login(self.email_user, self.email_password)
                    smtp.send_message(message)
            else:
                with smtplib.SMTP(self.config.MAIL_SERVER, self.config.MAIL_PORT, timeout=10) as smtp:
                    if self.config.MAIL_USE_TLS:
                        smtp.starttls()
                    if self.email_password:
                        smtp.login(self.email_user, self.email_password)
                    smtp.send_message(message)
            return True, None
        except smtplib.SMTPAuthenticationError:
            return False, "SMTP authentication failed. Check EMAIL_USER and EMAIL_PASSWORD."
        except smtplib.SMTPException as exc:
            return False, f"SMTP error: {exc}"
        except OSError as exc:
            return False, f"Network error while sending email: {exc}"
        except Exception as exc:
            return False, f"Unexpected email error: {exc}"

    def _build_body(self, lead: dict[str, str]) -> str:
        return "\n".join(
            [
                "A new lead was submitted.",
                f"Name: {lead.get('name', '')}",
                f"Company: {lead.get('company_name', '')}",
                f"Email: {lead.get('email', '')}",
                f"Website: {lead.get('company_website', '')}",
                f"Industry: {lead.get('industry', '')}",
                f"Lead score: {lead.get('lead_score', '')}",
            ]
        )
