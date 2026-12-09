from pydantic import BaseModel, ConfigDict, Field, field_validator

class VerifyOtpDTO(BaseModel):
    model_config = ConfigDict(str_strip_whitespace = True)

    request_id: str = Field(
        ...,
        min_length = 1,
        max_length = 100,
        description = "Request ID for the OTP",
        examples = ["123-345-56788"],
    )

    otp: str = Field(
        ...,
        min_length = 4,
        max_length = 8,
        pattern = r"^\d+$",
        description = "One-time password sent to the user",
        examples = ["482910"],
    )

    @field_validator("request_id")
    @classmethod
    def validate_request_id(cls, value: str) -> str:
        if not value:
            raise ValueError("request_id cannot be empty")
        return value

    @field_validator("otp")
    @classmethod
    def validate_otp(cls, value: str) -> str:
        if not value.isdigit():
            raise ValueError("otp must contain only digits")
        return value