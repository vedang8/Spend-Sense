import uuid
from app.db.base import Base
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Enum as SQLEnum, DateTime, func
from datetime import datetime, timezone
from app.common.enums import EmailTemplateType

class EmailTemplate(Base):
    __tablename__ = "email_templates"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid = True),
        primary_key = True,
        default = uuid.uuid4
    )

    email_template_type: Mapped[EmailTemplateType] = mapped_column(
        SQLEnum(
            EmailTemplateType,
            native_enum = True,  
            validate_strings = True,       
        ),
        unique = True,
        index = True,
        nullable = False,
    )

    title: Mapped[str] = mapped_column(
        String(100),
        nullable = False
    )

    subject: Mapped[str] = mapped_column(
        String(100),
        nullable = False
    )

    body: Mapped[str] = mapped_column(
        String,
        nullable = False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone = True),
        server_default = func.now(),
        default = lambda: datetime.now(timezone.utc),
        nullable = False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone = True),
        server_default = func.now(),
        onupdate = func.now(),
        nullable = False
    )