from enum import Enum

class QueueTaskType(str, Enum):
    SEND_OTP_VERIFICATION_EMAIL = 'send-otp-verification-email'