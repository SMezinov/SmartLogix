from pydantic import BaseModel


class Warehouse(BaseModel):
    warehouse_id: int
    name: str
    code: str
    location: str | None = None
    is_active: bool = True
