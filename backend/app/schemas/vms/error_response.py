from typing import Any
from pydantic import BaseModel

class ErrorDetail(BaseModel):
    code: str
    details: Any | None = None

class ErrorResponse(BaseModel):
    success: bool = False
    message: str
    error: ErrorDetail
