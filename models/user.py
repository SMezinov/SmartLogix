from datetime import datetime

from pydantic import BaseModel, Field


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
