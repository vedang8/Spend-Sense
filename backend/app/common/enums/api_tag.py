from enum import Enum

class ApiTag(str, Enum):
    HEALTH = "Health"
    AUTHENTICATION = "Authentication"