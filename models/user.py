from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class User(BaseModel):
    user_id: int
    first_name: str
    last_name: str
    email: str
    username: str
    password_hash: str = Field(exclude=True, repr=False)
    role_id: int
    warehouse_id: int | None = None
    is_blocked: bool = False
    created_at: datetime
    role_name: str | None = None

    @classmethod
    def from_query_result(cls, user_id, first_name, last_name, email, username,
                          password_hash, role_id, warehouse_id, is_blocked,
                          created_at, role_name):
        return cls(
            user_id=user_id,
            first_name=first_name,
            last_name=last_name,
            email=email,
            username=username,
            password_hash=password_hash,
            role_id=role_id,
            warehouse_id=warehouse_id,
            is_blocked=is_blocked,
            created_at=created_at,
            role_name=role_name
        )

    def is_admin(self) -> bool:
        return self.role_name in ('admin', 'owner') and not self.is_blocked


class LoginData(BaseModel):
    model_config = ConfigDict(extra='forbid')

    username: str = Field(min_length=2, max_length=30, pattern=r'^\S+$')
    password: str = Field(min_length=1, max_length=128, exclude=True, repr=False)


class UserCreate(LoginData):
    first_name: str = Field(max_length=100, pattern=r'\S')
    last_name: str = Field(max_length=100, pattern=r'\S')
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=128, exclude=True, repr=False)


class UserProfile(BaseModel):
    user_id: int
    username: str
    role_name: str
    is_blocked: bool


class BlockUpdate(BaseModel):
    model_config = ConfigDict(extra='forbid')

    is_blocked: bool = Field(strict=True)
