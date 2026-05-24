from pydantic import BaseModel, ConfigDict

from app.schemas.user import UserResponse


class DebtResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    from_user: UserResponse
    to_user: UserResponse
    amount: float
