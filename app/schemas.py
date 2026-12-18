from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):
    id: int
    email: EmailStr


class LoginResponse(UserResponse):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class LogoutResponse(BaseModel):
    message: str
class ProductResponse(BaseModel):
    id: int
    title: str
    description: str
    price_cents: int = Field(ge=0)
    category: str
    image_path: str

class CartItemCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product_id: int = Field(strict=True, gt=0, le=9223372036854775807)
    quantity: int = Field(default=1, strict=True, ge=1, le=9999)


class CartItemResponse(BaseModel):
    product_id: int
    title: str
    image_path: str
    price_cents: int
    quantity: int
    subtotal_cents: int


class CartResponse(BaseModel):
    items: list[CartItemResponse]
    total_quantity: int
    total_cents: int
