from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, trips, expenses, budget_categories, debts, tasks

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(trips.router)
api_router.include_router(expenses.router)
api_router.include_router(budget_categories.router)
api_router.include_router(debts.router)
api_router.include_router(tasks.router)
