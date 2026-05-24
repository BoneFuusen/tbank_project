from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.core.security import get_current_user_id
from app.schemas.expense import CreateExpenseRequest, ExpenseResponse
from app.services.expense_service import ExpenseService
from app.services.trip_service import TripService

router = APIRouter(prefix="/trips/{tripId}/expenses", tags=["Расходы"])


@router.get("/", response_model=list[ExpenseResponse])
async def list_expenses(
    tripId: int,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user_id),
):
    """Список всех расходов по поездке."""
    # Убеждаемся, что поездка существует
    await TripService(db).get_by_id(tripId)
    return await ExpenseService(db).get_by_trip(tripId)


@router.post("/", response_model=ExpenseResponse, status_code=201)
async def add_expense(
    tripId: int,
    data: CreateExpenseRequest,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user_id),
):
    """Добавить новый расход в поездку. Долги пересчитываются автоматически."""
    await TripService(db).get_by_id(tripId)
    return await ExpenseService(db).create(tripId, data)
