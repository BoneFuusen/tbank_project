from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.models.trip import Trip
from app.models.user import User
from app.models.budget_category import BudgetCategory
from app.models.trip_task import TripTask
from app.schemas.trip import CreateTripRequest


class TripService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_users_by_ids(self, ids: list[int]) -> list[User]:
        if not ids:
            return []
        result = await self.db.execute(select(User).where(User.id.in_(ids)))
        users = list(result.scalars().all())
        if len(users) != len(set(ids)):
            found_ids = {u.id for u in users}
            missing = set(ids) - found_ids
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Пользователи не найдены: {missing}",
            )
        return users

    async def get_by_id(self, trip_id: int) -> Trip:
        result = await self.db.execute(select(Trip).where(Trip.id == trip_id))
        trip = result.scalar_one_or_none()
        if not trip:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Поездка не найдена")
        return trip

    async def get_by_user(self, user_id: int) -> list[Trip]:
        # Возвращаем поездки, в которых пользователь является участником
        result = await self.db.execute(
            select(Trip).where(Trip.participants.any(User.id == user_id))
        )
        return list(result.scalars().all())

    async def create(self, data: CreateTripRequest, owner_id: int) -> Trip:
        if data.end_date <= data.start_date:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Дата окончания должна быть позже даты начала",
            )

        # Собираем участников (включая владельца, если его нет в списке)
        all_ids = list(set(data.participant_ids) | {owner_id})
        participants = await self._get_users_by_ids(all_ids)

        trip = Trip(
            title=data.title,
            description=data.description,
            start_date=data.start_date,
            end_date=data.end_date,
            total_budget=data.total_budget,
            owner_id=owner_id,
            participants=participants,
        )
        self.db.add(trip)
        await self.db.flush()  # получаем trip.id

        # Создаём категории бюджета
        for cat_data in data.budget_categories:
            self.db.add(BudgetCategory(
                trip_id=trip.id,
                category=cat_data.category,
                limit=cat_data.limit,
                spent=0.0,
            ))

        # Создаём задачи
        for task_data in data.tasks:
            self.db.add(TripTask(
                trip_id=trip.id,
                title=task_data.title,
                is_completed=False,
            ))

        await self.db.flush()
        await self.db.refresh(trip)
        return trip

    def get_spent_amount(self, trip: Trip) -> float:
        return sum(e.amount for e in trip.expenses)
