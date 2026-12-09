import uuid
from typing import TYPE_CHECKING
from app.db.base import Base
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Boolean, DateTime, func
from datetime import datetime
from sqlalchemy.orm import relationship

if TYPE_CHECKING:
    from app.models.otp import Otp

class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid = True),
        primary_key = True,
        default = uuid.uuid4
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable = False
    )

    email: Mapped[str] = mapped_column(
        String(100),
        nullable = False,
        unique = True,
        index = True
    )

    password: Mapped[str] = mapped_column(
        String(255),
        nullable = False
    )

    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default = False,
        server_default = "false",
        nullable = False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default = True,
        server_default = "true",
        nullable = False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone = True),
        server_default = func.now(),
        nullable = False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone = True),
        server_default = func.now(),
        onupdate = func.now(),
        nullable = False
    )

    otps: Mapped[list["Otp"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )