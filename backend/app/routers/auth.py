from fastapi import APIRouter, Depends, status
from app.common.enums import ApiTag
from app.schemas.dtos.auth import RegisterDTO
from app.schemas.vms.auth import RegisterViewModel, RegisterDataViewModel
from app.db.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.auth import AuthService

router = APIRouter(
    prefix = "/auth",
    tags = [ApiTag.AUTHENTICATION]
)

@router.post(
    "/register",
    summary = "Register a new user",
    status_code = status.HTTP_201_CREATED,
    response_model = RegisterViewModel,
    description=(
        "Registers a new user account with validated user details "
        "and hashed password."
    ),
)
async def register_user(
    payload: RegisterDTO,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    response = await service.register(payload)

    register_data = RegisterDataViewModel(
        request_id = str(response),
    )

    return RegisterViewModel(data=register_data)
