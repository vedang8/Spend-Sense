from typing import Any, Generic, TypeVar
from pydantic import BaseModel

T = TypeVar("T")

class SuccessResponse(BaseModel, Generic[T]):
    """Standard envelope returned by successful API endpoints."""
    
    success: bool = True
    message: str
    data: T | None = None
    meta: dict[str, Any] | None = None