from pydantic import BaseModel
from app.schemas.vms.success_response import SuccessResponse
from app.common.enums import Message

class RegisterDataViewModel(BaseModel):
    request_id: str
    
class RegisterViewModel(SuccessResponse[RegisterDataViewModel]):
    def __init__(self, data: RegisterDataViewModel):
        super().__init__(
            message = Message.USER_REGISTERED_SUCCESSFULLY,
            data = data
        )