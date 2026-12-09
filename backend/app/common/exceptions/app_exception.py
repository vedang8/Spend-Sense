
from typing import Any

class AppException(Exception):
    def __init__(
        self,
        message: str,
        status_code: int,
        details: Any | None = None,
        code: str = "application_error",
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details
        self.code = code

class ConflictException(AppException):
    def __init__(self, message: str, details: Any | None = None):
        super().__init__(
            status_code = 409,
            message = message,
            details = details,
            code = "conflict",
        )

class BadRequestException(AppException):
    def __init__(self, message: str, details: Any | None = None):
        super().__init__(
            status_code = 400,
            message = message,
            details = details,
            code = "bad_request",
        )