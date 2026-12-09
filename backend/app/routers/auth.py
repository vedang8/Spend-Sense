from fastapi import APIRouter, Depends, status, Request
from app.common.enums import ApiTag
from app.schemas.dtos.auth import RegisterDTO, VerifyOtpDTO
from app.schemas.vms.auth import RegisterViewModel, RegisterDataViewModel, VerifyOtpViewModel
from app.db.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.auth import AuthService, OtpService
from app.core.rate_limiter import limiter

auth_router = APIRouter(
    prefix = "/auth",
    tags = [ApiTag.AUTHENTICATION]
)

@auth_router.post(
    "/register",
    summary = "Register a new user",
    status_code = status.HTTP_201_CREATED,
    response_model = RegisterViewModel,
    description = (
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

@auth_router.post(
    "/verify-otp",
    summary = "Verify User OTP",
    status_code = status.HTTP_200_OK,
    response_model = VerifyOtpViewModel,
    description = ("Verifies user otp during registration")
)
@limiter.limit("5/minute")
async def verify_otp(
    request: Request,
    payload: VerifyOtpDTO,
    db: AsyncSession = Depends(get_db)
):
    service = OtpService(db)
    
    await service.verify_otp(payload)

    return VerifyOtpViewModel()
    