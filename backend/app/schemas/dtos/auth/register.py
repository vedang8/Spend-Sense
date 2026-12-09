from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator
import re

class RegisterDTO(BaseModel):
    name: str = Field(
        ...,
        min_length = 2,
        max_length = 100,
        description = "User name of the user"
    )

    email: EmailStr = Field(
        ...,
        description = "Email address of the user"
    )

    password: str = Field(
        ...,
        min_length = 8,
        max_length = 128,
        description = "Password must be 8-12 characters"
    )

    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        # Remove leading/trailing whitespace
        v = v.strip()
        
        # EmailStr already validates email format, but we add extra checks
        
        # Check for common disposable email domains (optional)
        disposable_domains = ['tempmail.com', 'throwaway.com', 'mailinator.com']
        domain = v.split('@')[-1].lower()
        if domain in disposable_domains:
            raise ValueError('Disposable email addresses are not allowed')
        
        # Check for common typos in domain
        common_typos = ['gmial.com', 'gmail.con', 'yaho.com']
        if domain in common_typos:
            raise ValueError(f'Did you mean {domain.replace("gmial", "gmail").replace("con", "com")}?')
        
        # Check for plus addressing (optional - block if not allowed)
        # if '+' in v.split('@')[0]:
        #     raise ValueError('Email addresses with plus addressing are not allowed')
        
        return v.lower()

    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        # Check length
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long.')
        if len(v) > 12:
            raise ValueError('Password must not exceed 12 characters.')

        # Check for upper-case character
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least 1 uppercase character.')
        
        # Check for lower-case character
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least 1 lowercase character.')

        # Check for numerical character
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least 1 numerical character.')

        # Check for special character
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character (!@#$%^&*(),.?":{}|<>)')

        return v