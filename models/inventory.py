from pydantic import BaseModel, Field


class Inventory(BaseModel):
    warehouse_id: int
    product_id: int
    quantity: int = Field(default=0, ge=0, strict=True)
