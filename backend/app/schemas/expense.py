from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

from app.schemas.user import UserResponse


class CreateExpenseRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    amount: float = Field(gt=0)
    category: str = Field(min_length=1, max_length=100)
    paid_by_id: int
    split_with_ids: list[int] = Field(min_length=1)


class ExpenseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    amount: float
    date: datetime
    category: str
    paid_by: UserResponse
    split_with: list[UserResponse] = []
