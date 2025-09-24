from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from uuid import UUID
from app.schemas.user import UserCreate, UserOut, UserUpdate
from app.services import user_service

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def create_user(user_in: UserCreate, session: AsyncSession = Depends(get_session)):
    existing = await user_service.get_user_by_email(session, user_in.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = await user_service.create_user(session, email=user_in.email, full_name=user_in.full_name)
    return user


@router.get("/{user_id}", response_model=UserOut)
async def get_user(user_id: UUID, session: AsyncSession = Depends(get_session)):
    user = await user_service.get_user(session, str(user_id))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/", response_model=list[UserOut])
async def list_users(skip: int = 0, limit: int = 100, session: AsyncSession = Depends(get_session)):
    return await user_service.list_users(session, skip=skip, limit=limit)


@router.patch("/{user_id}", response_model=UserOut)
async def update_user(user_id: UUID, user_in: UserUpdate, session: AsyncSession = Depends(get_session)):
    user = await user_service.update_user(session, str(user_id), full_name=user_in.full_name)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: UUID, session: AsyncSession = Depends(get_session)):
    ok = await user_service.delete_user(session, str(user_id))
    if not ok:
        raise HTTPException(status_code=404, detail="User not found")
    return None
