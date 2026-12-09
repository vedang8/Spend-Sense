import logging
import secrets
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.exceptions import AppException, BadRequestException
from app.models import Otp, User
from app.repositories.otp import OtpRepository
from app.repositories.auth import AuthRepository
from app.tasks.email_tasks import send_otp_verification_email
from app.schemas.dtos.auth import VerifyOtpDTO
from app.common.enums import Message
import hmac

logger = logging.getLogger(__name__)

class OtpService:
    def __init__(self, session: AsyncSession):
        self.auth_repo = AuthRepository(session)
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

    async def verify_otp(self, payload: VerifyOtpDTO):
        try:
            otp_request = await self.otp_repo.get_otp_request(payload.request_id)

            if otp_request is None or otp_request.is_used:
                raise BadRequestException(message = Message.INVALID_OTP_REQUEST)

            now = datetime.now(timezone.utc)
            if otp_request.expires_at <= now:
                raise BadRequestException(message = Message.EXPIRED_OTP_REQUEST)
    
            is_valid = hmac.compare_digest(
                str(otp_request.code),
                str(payload.otp),
            )

            if not is_valid:
                raise BadRequestException(message = Message.INVALID_OTP_REQUEST)

            marked = await self.otp_repo.mark_as_used(otp_request.id)
            if not marked:
                raise BadRequestException(message = Message.OTP_VERIFICATION_FAILED)
            
            user_marked = await self.auth_repo.mark_user_as_verified(otp_request.user_id)
            if not user_marked:
                raise BadRequestException(message = Message.USER_VERIFICATION_FAILED)
            
        except AppException:
            raise 