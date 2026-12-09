import logging
import secrets
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.exceptions import AppException
from app.models import Otp, User
from app.repositories.otp import OtpRepository
from app.tasks.email_tasks import send_otp_verification_email

logger = logging.getLogger(__name__)


class OtpService:
    def __init__(self, session: AsyncSession):
        self.otp_repo = OtpRepository(session)

    async def issue_verification_otp(self, user: User) -> Otp:
        code = f"{secrets.randbelow(1_000_000):06d}"
        otp = Otp(
            user_id = user.id,
            code = code,
            expires_at = datetime.now(timezone.utc) + timedelta(minutes=10),
            is_used = False,
        )

        try:
            saved_otp = await self.otp_repo.create(otp)
        except AppException:
            raise
        except Exception as exc:
            logger.exception("Could not issue verification OTP")
            raise AppException(
                message="The verification code could not be issued.",
                status_code=500,
                code="otp_issue_failed",
            ) from exc

        try:
            send_otp_verification_email.delay(
                recipient=user.email,
                context={"otp_code": code},
            )
        except Exception as exc:
            logger.exception("Could not enqueue OTP verification email")
            raise AppException(
                message="The verification email could not be queued. Please try again.",
                status_code=503,
                code="email_queue_unavailable",
            ) from exc

        return saved_otp