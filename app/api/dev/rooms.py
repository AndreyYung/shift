from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dev.deps import get_current_user, require_admin
from app.db.database import get_session
from app.models.models import User
from app.schemas.schemas import RoomCreate, RoomOut, TimeSlotCreate, TimeSlotOut
from app.services.room_service import RoomService

router = APIRouter(prefix="/rooms", tags=["rooms"])


@router.get("/", response_model=list[RoomOut])
async def list_rooms(
    session: AsyncSession = Depends(get_session),
    _: User = Depends(get_current_user),
):
    """List all rooms with their time slots."""
    return await RoomService(session).get_all()


@router.get("/{room_id}", response_model=RoomOut)
async def get_room(
    room_id: int,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(get_current_user),
):
    """Get a specific room by ID."""
    return await RoomService(session).get_by_id(room_id)


@router.post("/", response_model=RoomOut, status_code=201)
async def create_room(
    data: RoomCreate,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(require_admin),
):
    """Create a new room (admin only)."""
    return await RoomService(session).create(data)


@router.post("/{room_id}/slots", response_model=TimeSlotOut, status_code=201)
async def add_slot(
    room_id: int,
    data: TimeSlotCreate,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(require_admin),
):
    """Add a time slot to a room (admin only)."""
    return await RoomService(session).add_slot(room_id, data)


@router.delete("/{room_id}/slots/{slot_id}", status_code=204)
async def delete_slot(
    room_id: int,
    slot_id: int,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(require_admin),
):
    """Delete a time slot from a room (admin only)."""
    await RoomService(session).delete_slot(room_id, slot_id)
