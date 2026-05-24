from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserCreate(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=8, max_length=100)
    phone: str | None = None


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    username: str | None = Field(default=None, min_length=3, max_length=100)
    password: str | None = Field(default=None, min_length=8, max_length=100)
    phone: str | None = None
    is_active: bool | None = None


class UserResponse(BaseModel):
    """Схема пользователя по спецификации: id, name, phone."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str       # маппится из User.name (property → username)
    phone: str | None = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
