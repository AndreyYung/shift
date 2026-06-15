from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dev.deps import get_current_user, require_admin
from app.db.database import get_session
from app.models.models import User
from app.schemas.schemas import BookingCreate, BookingOut, RoomAvailability
from app.services.booking_service import BookingService

router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.get("/availability", response_model=list[RoomAvailability])
async def get_availability(
    booking_date: date = Query(..., description="Date to check availability (YYYY-MM-DD)"),
    session: AsyncSession = Depends(get_session),
    _: User = Depends(get_current_user),
):
    """Get availability of all rooms for a specific date."""
    return await BookingService(session).get_availability(booking_date)


@router.post("/", response_model=BookingOut, status_code=201)
async def create_booking(
    data: BookingCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Create a new booking."""
    return await BookingService(session).create_booking(data, current_user)


@router.get("/my", response_model=list[BookingOut])
async def my_bookings(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Get current user's bookings."""
    return await BookingService(session).get_my_bookings(current_user)


@router.get("/", response_model=list[BookingOut])
async def all_bookings(
    session: AsyncSession = Depends(get_session),
    _: User = Depends(require_admin),
):
    """Get all bookings (admin only)."""
    return await BookingService(session).get_all_bookings()


@router.delete("/{booking_id}", status_code=204)
async def cancel_booking(
    booking_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Cancel a booking. Employees can only cancel their own bookings."""
    await BookingService(session).cancel_booking(booking_id, current_user)
