import asyncio
import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.enums import EmailTemplateType
from app.models.email_template import EmailTemplate  
from app.db.database import AsyncSessionLocal

OTP_VERIFICATION_BODY = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Verify Your Account</title>
</head>
<body style="margin: 0; padding: 24px; font-family: Arial, sans-serif; background-color: #f4f6f8; color: #1f2937;">
  <div style="max-width: 520px; margin: 0 auto; background: #ffffff; border-radius: 8px; padding: 32px; border: 1px solid #e5e7eb;">
    <h2 style="margin-top: 0; font-size: 20px; color: #111827;">Verify your email address</h2>
    <p style="line-height: 1.5; color: #374151;">
      Hi {{user_name}},
    </p>
    <p style="line-height: 1.5; color: #374151;">
      Use the one-time password (OTP) below to complete your verification. This code will expire in {{expiry_minutes}} minutes.
    </p>
    <div style="margin: 24px 0; padding: 16px; text-align: center; background-color: #f3f4f6; border-radius: 6px; letter-spacing: 6px; font-size: 28px; font-weight: bold; color: #111827;">
      {{otp_code}}
    </div>
    <p style="line-height: 1.5; font-size: 13px; color: #6b7280;">
      If you did not request this verification code, you can safely ignore this email.
    </p>
  </div>
</body>
</html>
""".strip()

DEFAULT_EMAIL_TEMPLATES: list[dict] = [
    {
        "email_template_type": EmailTemplateType.OTP_VERIFICATION,
        "title": "OTP Verification",
        "subject": "Your verification code is {{otp_code}}",
        "body": OTP_VERIFICATION_BODY,
    },
]

async def seed_email_templates(session: AsyncSession) -> None:
    """Create or update default email templates idempotently."""
    for template_data in DEFAULT_EMAIL_TEMPLATES:
        template_type = template_data["email_template_type"]

        stmt = select(EmailTemplate).where(
            EmailTemplate.email_template_type == template_type
        )
        existing = await session.scalar(stmt)

        if existing is not None:
            existing.title = template_data["title"]
            existing.subject = template_data["subject"]
            existing.body = template_data["body"]
        else:
            new_template = EmailTemplate(**template_data)
            session.add(new_template)

    await session.commit()

async def run_seeder() -> None:
    async with AsyncSessionLocal() as session:
        try:
            await seed_email_templates(session)
        except Exception:
            await session.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(run_seeder())