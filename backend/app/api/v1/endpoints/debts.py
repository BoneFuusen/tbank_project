from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.core.security import get_current_user_id
from app.models.debt import Debt
from app.schemas.debt import DebtResponse
from app.services.trip_service import TripService

router = APIRouter(prefix="/trips/{tripId}/debts", tags=["Долги"])


@router.get("/", response_model=list[DebtResponse])
async def list_debts(
    tripId: int,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user_id),
):
    """Рассчитанные долги участников поездки (кто кому должен)."""
    await TripService(db).get_by_id(tripId)
    result = await db.execute(
        select(Debt).where(Debt.trip_id == tripId)
    )
    return list(result.scalars().all())
