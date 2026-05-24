from collections import defaultdict
from datetime import datetime, timezone

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.models.expense import Expense
from app.models.user import User
from app.models.debt import Debt
from app.models.budget_category import BudgetCategory
from app.schemas.expense import CreateExpenseRequest


class ExpenseService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_users_by_ids(self, ids: list[int]) -> list[User]:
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

    async def get_by_trip(self, trip_id: int) -> list[Expense]:
        result = await self.db.execute(
            select(Expense).where(Expense.trip_id == trip_id)
        )
        return list(result.scalars().all())

    async def create(self, trip_id: int, data: CreateExpenseRequest) -> Expense:
        # Проверяем payer
        payer_result = await self.db.execute(select(User).where(User.id == data.paid_by_id))
        payer = payer_result.scalar_one_or_none()
        if not payer:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Плательщик не найден")

        # Проверяем участников разделения
        split_users = await self._get_users_by_ids(data.split_with_ids)

        expense = Expense(
            trip_id=trip_id,
            title=data.title,
            amount=data.amount,
            date=datetime.now(timezone.utc),
            category=data.category,
            paid_by_id=data.paid_by_id,
            split_with=split_users,
        )
        self.db.add(expense)
        await self.db.flush()

        # Обновляем потраченное в категории бюджета
        await self._update_budget_category(trip_id, data.category, data.amount)

        # Пересчитываем долги по всей поездке
        await self._recalculate_debts(trip_id)

        await self.db.refresh(expense)
        return expense

    async def _update_budget_category(self, trip_id: int, category: str, amount: float) -> None:
        result = await self.db.execute(
            select(BudgetCategory).where(
                BudgetCategory.trip_id == trip_id,
                BudgetCategory.category == category,
            )
        )
        budget_cat = result.scalar_one_or_none()
        if budget_cat:
            budget_cat.spent += amount

    async def _recalculate_debts(self, trip_id: int) -> None:
        """
        Алгоритм минимизации долгов:
        1. Считаем net-баланс каждого участника (сколько заплатил - сколько должен был)
        2. Разделяем на кредиторов (положительный баланс) и должников (отрицательный)
        3. Жадно погашаем долги
        """
        expenses_result = await self.db.execute(
            select(Expense).where(Expense.trip_id == trip_id)
        )
        expenses = list(expenses_result.scalars().all())

        # Считаем баланс: положительный = должны тебе, отрицательный = ты должен
        balance: dict[int, float] = defaultdict(float)
        for exp in expenses:
            split_count = len(exp.split_with)
            if split_count == 0:
                continue
            share = exp.amount / split_count
            balance[exp.paid_by_id] += exp.amount  # заплатил за всех
            for user in exp.split_with:
                balance[user.id] -= share           # каждый должен свою долю

        # Удаляем старые долги по этой поездке
        await self.db.execute(delete(Debt).where(Debt.trip_id == trip_id))

        # Формируем списки кредиторов и должников
        creditors = sorted(
            [(uid, bal) for uid, bal in balance.items() if bal > 0.01],
            key=lambda x: -x[1],
        )
        debtors = sorted(
            [(uid, -bal) for uid, bal in balance.items() if bal < -0.01],
            key=lambda x: -x[1],
        )

        # Жадный алгоритм минимизации переводов
        ci, di = 0, 0
        creds = [list(c) for c in creditors]
        debts = [list(d) for d in debtors]

        while ci < len(creds) and di < len(debts):
            creditor_id, credit = creds[ci]
            debtor_id, debt = debts[di]
            amount = min(credit, debt)

            if amount > 0.01:
                self.db.add(Debt(
                    trip_id=trip_id,
                    from_user_id=debtor_id,
                    to_user_id=creditor_id,
                    amount=round(amount, 2),
                ))

            creds[ci][1] -= amount
            debts[di][1] -= amount

            if creds[ci][1] < 0.01:
                ci += 1
            if debts[di][1] < 0.01:
                di += 1
