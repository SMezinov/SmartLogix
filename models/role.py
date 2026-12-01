from typing import Literal

from pydantic import BaseModel


class Role(BaseModel):
    role_id: int
    role_name: Literal['owner', 'admin', 'user']
