from pydantic import BaseModel, field_validator
import re
from datetime import datetime

class UserCreate(BaseModel):
    login: str
    password: str
    
    @field_validator('login')
    def validate_login(cls, v):
        if len(v) < 3 or len(v) > 32:
            raise ValueError('Логин должен быть от 3 до 32 символов')
        if not re.match(r'^[a-zA-Z0-9._-]+$', v):
            raise ValueError('Логин может содержать только латиницу, цифры, точки, дефисы и подчеркивания')
        return v
    
    @field_validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Пароль должен быть не менее 8 символов')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Пароль должен содержать хотя бы одну заглавную букву')
        if not re.search(r'[a-z]', v):
            raise ValueError('Пароль должен содержать хотя бы одну строчную букву')
        if not re.search(r'[0-9]', v):
            raise ValueError('Пароль должен содержать хотя бы одну цифру')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Пароль должен содержать хотя бы один спецсимвол')
        return v

class UserResponse(BaseModel):
    id: int
    login: str
    created_at: datetime
    
    class Config:
        from_attributes = True