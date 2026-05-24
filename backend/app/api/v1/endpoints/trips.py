from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.core.security import get_current_user_id
from app.schemas.trip import CreateTripRequest, TripResponse
from app.services.trip_service import TripService

router = APIRouter(prefix="/trips", tags=["Поездки"])


@router.get("/", response_model=list[TripResponse])
async def list_trips(
    userId: int,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user_id),
):
    """Список поездок пользователя."""
    service = TripService(db)
    trips = await service.get_by_user(userId)
    for trip in trips:
        trip.spent_amount = service.get_spent_amount(trip)
    return trips


@router.post("/", response_model=TripResponse, status_code=201)
async def create_trip(
    data: CreateTripRequest,
    db: AsyncSession = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id),
):
    """Создать новую совместную поездку."""
    service = TripService(db)
    trip = await service.create(data, owner_id=current_user_id)
    trip.spent_amount = 0.0
    return trip


@router.get("/{tripId}", response_model=TripResponse)
async def get_trip(
    tripId: int,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user_id),
):
    """Подробная информация о поездке."""
    service = TripService(db)
    trip = await service.get_by_id(tripId)
    trip.spent_amount = service.get_spent_amount(trip)
    return trip
