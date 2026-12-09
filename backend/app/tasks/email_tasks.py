import html
import re
import smtplib
from email.message import EmailMessage
from typing import Any
from sqlalchemy import create_engine, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.common.enums import EmailTemplateType, QueueTaskType, QueueType
from app.core.config import settings
from app.models import EmailTemplate
from app.tasks.celery_app import celery_app

_PLACEHOLDER_PATTERN = re.compile(r"{{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*}}")
_sync_engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)


def _render_text(template_str: str, context: dict[str, Any], *, escape_html: bool) -> str:
    def replace_placeholder(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in context:
            raise ValueError(f"Missing email template value: {key}")
        value = str(context[key])
        return html.escape(value) if escape_html else value

    return _PLACEHOLDER_PATTERN.sub(replace_placeholder, template_str)


def _send_template_email(
    recipient: str,
    template_type: EmailTemplateType,
    context: dict[str, Any],
) -> None:
    with Session(_sync_engine) as session:
        template = session.scalar(
            select(EmailTemplate).where(
                EmailTemplate.email_template_type == template_type
            )
        )
        if template is None:
            raise LookupError(
                f"No email template is seeded for '{template_type.value}'."
            )
        subject = _render_text(template.subject, context, escape_html=False)
        body = _render_text(template.body, context, escape_html=True)

    if not settings.SMTP_HOST or not settings.EMAIL_FROM:
        raise RuntimeError(
            "SMTP_HOST and EMAIL_FROM must be configured to send email."
        )
    if settings.SMTP_USERNAME and not settings.SMTP_PASSWORD:
        raise RuntimeError(
            "SMTP_PASSWORD is required when SMTP_USERNAME is configured."
        )

    message = EmailMessage()
    message["From"] = settings.EMAIL_FROM
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body, subtype="html")

    with smtplib.SMTP(
        settings.SMTP_HOST,
        settings.SMTP_PORT,
        timeout = settings.SMTP_TIMEOUT_SECONDS,
    ) as smtp:
        if settings.SMTP_USE_TLS:
            smtp.starttls()
        if settings.SMTP_USERNAME:
            smtp.login(
                settings.SMTP_USERNAME,
                settings.SMTP_PASSWORD or "",
            )
        smtp.send_message(message)


@celery_app.task(
    name = QueueTaskType.SEND_OTP_VERIFICATION_EMAIL.value,
    queue = QueueType.SEND_EMAIL.value,
    autoretry_for = (smtplib.SMTPException, OSError, SQLAlchemyError),
    retry_backoff = True,
    retry_jitter = True,
    max_retries = 5,
)
def send_otp_verification_email(
    recipient: str,
    context: dict[str, Any],
) -> None:
    _send_template_email(
        recipient = recipient,
        template_type = EmailTemplateType.OTP_VERIFICATION,
        context = context,
    )
