from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token
from app.db.database import get_session
from app.schemas.schemas import Token, UserCreate, UserOut
from app.services.user_service import UserService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=201)
async def register(data: UserCreate, session: AsyncSession = Depends(get_session)):
    """Register a new user."""
    return await UserService(session).create(data)


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_session),
):
    """Authenticate and get a JWT access token."""
    user = await UserService(session).authenticate(form_data.username, form_data.password)
    token = create_access_token({"sub": user.username, "role": user.role})
    return Token(access_token=token)
