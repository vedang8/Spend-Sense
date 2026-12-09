import logging
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import User
from app.common.exceptions import AppException
from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)

class AuthRepository(BaseRepository[User]):
    def __init__(self, db: AsyncSession):
        super().__init__(User, db)

    async def get_by_email(self, email: str) -> User | None:
        result = await self.db.execute(
            select(User).where(
                User.email == email
            )
        )
        return result.scalar_one_or_none()

    async def create(self, user: User) -> User:
        try:
            self.session.add(user)
            await self.session.commit()
            await self.session.refresh(user)
            return user
        except SQLAlchemyError as exc:
            await self.session.rollback()
            logger.exception("Failed to persist user")
            raise AppException(
                message="The user could not be saved.",
                status_code=500,
                code="user_persistence_failed",
            ) from exc

    async def mark_user_as_verified(self, user_id: str) -> bool:
        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(
                is_verified = True,
                is_active = True
            )
        )

        result = await self.session.execute(stmt)
        await self.session.commit()
        return (result.rowcount or 0) > 0
        