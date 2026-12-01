from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class StockMovement(BaseModel):
    movement_id: int
    product_id: int
    movement_type: Literal['RECEIVE', 'TRANSFER', 'ISSUE']
    from_warehouse_id: int | None = None
    to_warehouse_id: int | None = None
    quantity: int = Field(gt=0, strict=True)
    created_by: int
    created_at: datetime
    note: str | None = None
