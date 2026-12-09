from enum import Enum

class Message(str, Enum):
    USER_REGISTERED_SUCCESSFULLY = "User registered successfully."
    USER_ALREADY_EXISTS = "User with this email already exists."
    INVALID_OTP_REQUEST = "Otp request is invalid."
    EXPIRED_OTP_REQUEST = "Otp request has been expired."
    OTP_VERIFICATION_FAILED = "Otp verification failed."
    USER_VERIFICATION_FAILED = "User verification failed."
    OTP_VERFIED_SUCCESSFULLY = "Otp is verified successfully. Please login."