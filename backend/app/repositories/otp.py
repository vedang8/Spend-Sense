import logging
import uuid
from datetime import datetime, timezone
from sqlalchemy import select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Otp
from app.common.exceptions import AppException
from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)

class OtpRepository(BaseRepository[Otp]):
    def __init__(self, db: AsyncSession):
        super().__init__(Otp, db)

    async def create(self, otp: Otp) -> Otp:
        try:
            await self.session.execute(
                update(Otp)
                .where(
                    Otp.user_id == otp.user_id,
                    Otp.is_used.is_(False),
                )
                .values(is_used=True)
            )
            self.session.add(otp)
            await self.session.commit()
            await self.session.refresh(otp)
            return otp
        except SQLAlchemyError as exc:
            await self.session.rollback()
            logger.exception("Failed to persist OTP")
            raise AppException(
                message="The verification code could not be saved.",
                status_code=500,
                code="otp_persistence_failed",
            ) from exc

    async def get_latest_valid(self, user_id: uuid.UUID) -> Otp | None:
        try:
            result = await self.session.execute(
                select(Otp)
                .where(
                    Otp.user_id == user_id,
                    Otp.is_used.is_(False),
                    Otp.expires_at > datetime.now(timezone.utc),
                )
                .order_by(Otp.created_at.desc())
                .limit(1)
            )
            return result.scalar_one_or_none()
        except SQLAlchemyError as exc:
            await self.session.rollback()
            logger.exception("Failed to look up OTP")
            raise AppException(
                message="The verification code could not be checked.",
                status_code=500,
                code="otp_lookup_failed",
            ) from exc

    async def get_otp_request(self, request_id: uuid.UUID) -> Otp | None:
        result = await self.session.execute(
            select(Otp)
            .where(
                Otp.id == request_id
            )
        )
        return result.scalar_one_or_none()

    async def mark_as_used(self, otp_id: str) -> bool:
        stmt = (
            update(Otp)
            .where(Otp.id == otp_id)
            .values(is_used = True)
        )

        result = await self.session.execute(stmt)
        await self.session.commit()
        return (result.rowcount or 0) > 0