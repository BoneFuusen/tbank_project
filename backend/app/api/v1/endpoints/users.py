from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.user import UserResponse
from app.services.user_service import UserService
from app.core.security import get_current_user_id

router = APIRouter(prefix="/users", tags=["Пользователи"])


@router.get("/", response_model=list[UserResponse])
async def list_users(
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user_id),
):
    """Список всех пользователей (для поиска участников поездки)."""
    return await UserService(db).get_all()
