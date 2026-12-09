from app.schemas.vms.success_response import SuccessResponse
from app.common.enums import Message

class VerifyOtpViewModel(SuccessResponse):
    def __init__(self):
        super().__init__(
            message = Message.OTP_VERIFIED_SUCCESSFULLY
        )