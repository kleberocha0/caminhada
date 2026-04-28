"""Schemas Pydantic da Loja."""
from pydantic import BaseModel, Field


class ProductOut(BaseModel):
    id: int
    sku: str
    name: str
    description: str | None
    price_cents: int
    stock: int

    model_config = {"from_attributes": True}


class CheckoutItem(BaseModel):
    product_id: int
    quantity: int = Field(ge=1, le=20)


class CheckoutIn(BaseModel):
    items: list[CheckoutItem] = Field(min_length=1, max_length=20)
    user_email: str | None = None
    user_phone: str | None = None


class CheckoutOut(BaseModel):
    order_id: int
    payment_url: str
    external_reference: str
