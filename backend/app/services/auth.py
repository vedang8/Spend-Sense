import logging
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.exceptions import AppException, ConflictException
from app.common.enums import Message
from app.models import User
from app.repositories.auth import AuthRepository
from app.schemas.dtos.auth import RegisterDTO
from app.services.otp import OtpService
from app.utils.security import hash_password

logger = logging.getLogger(__name__)

class AuthService:
    def __init__(self, session: AsyncSession):
        self.auth_repo = AuthRepository(session)
        self.otp_service = OtpService(session)

    async def register(self, payload: RegisterDTO) -> User:
        try:
            # Check if user with the same email already exists
            existing = await self.auth_repo.get_by_email(payload.email)
            if existing:
                raise ConflictException(message = Message.USER_ALREADY_EXISTS)

            user = User(
                email = payload.email,
                password = hash_password(payload.password),
                name = payload.name,
                is_active = False,
                is_verified = False,
            )
            user = await self.auth_repo.create(user)

            otp_data = await self.otp_service.issue_verification_otp(user)

            return otp_data.id
        
        except AppException:
            raise
        except Exception as exc:
            logger.exception("User registration failed")
            raise AppException(
                message="Registration could not be completed.",
                status_code=500,
                code="registration_failed",
            ) from exc