from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

from app.schemas.user import UserResponse


class BudgetCategoryCreate(BaseModel):
    category: str
    limit: float = Field(gt=0)


class TripTaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)


class CreateTripRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None
    start_date: datetime
    end_date: datetime
    total_budget: float = Field(gt=0)
    participant_ids: list[int] = Field(default_factory=list)
    budget_categories: list[BudgetCategoryCreate] = Field(default_factory=list)
    tasks: list[TripTaskCreate] = Field(default_factory=list)


class BudgetCategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    category: str
    spent: float
    limit: float


class TripTaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    is_completed: bool


class TripResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    start_date: datetime
    end_date: datetime
    total_budget: float
    spent_amount: float = 0.0
    participants: list[UserResponse] = []
    created_at: datetime
    updated_at: datetime
