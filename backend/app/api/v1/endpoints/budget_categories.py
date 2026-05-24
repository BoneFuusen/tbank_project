from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.core.security import get_current_user_id
from app.models.budget_category import BudgetCategory
from app.schemas.trip import BudgetCategoryResponse
from app.services.trip_service import TripService

router = APIRouter(prefix="/trips/{tripId}/budget-categories", tags=["Бюджет"])


@router.get("/", response_model=list[BudgetCategoryResponse])
async def list_budget_categories(
    tripId: int,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user_id),
):
    """Распределение бюджета по категориям (лимиты и фактические траты)."""
    await TripService(db).get_by_id(tripId)
    result = await db.execute(
        select(BudgetCategory).where(BudgetCategory.trip_id == tripId)
    )
    return list(result.scalars().all())
