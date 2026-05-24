from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.core.security import get_current_user_id
from app.models.trip_task import TripTask
from app.schemas.trip import TripTaskResponse
from app.services.trip_service import TripService

router = APIRouter(prefix="/trips/{tripId}/tasks", tags=["Задачи"])


@router.get("/", response_model=list[TripTaskResponse])
async def list_tasks(
    tripId: int,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user_id),
):
    """Чек-лист задач по поездке."""
    await TripService(db).get_by_id(tripId)
    result = await db.execute(
        select(TripTask).where(TripTask.trip_id == tripId)
    )
    return list(result.scalars().all())
