from pydantic import BaseModel


class Product(BaseModel):
    product_id: int
    sku: str
    name: str
    description: str | None = None
    is_active: bool = True
