from enum import Enum

class Message(str, Enum):
    USER_REGISTERED_SUCCESSFULLY = "User registered successfully."
    USER_ALREADY_EXISTS = "User with this email already exists."