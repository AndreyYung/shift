from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.models.models import Booking, Room, TimeSlot, User, UserRole
from app.schemas.schemas import BookingCreate, RoomAvailability, SlotAvailability


class BookingService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_availability(self, booking_date: date) -> list[RoomAvailability]:
        rooms_result = await self.session.execute(
            select(Room).options(selectinload(Room.slots))
        )
        rooms = list(rooms_result.scalars().all())

        bookings_result = await self.session.execute(
            select(Booking).where(Booking.booking_date == booking_date)
        )
        booked_slot_ids = {b.slot_id for b in bookings_result.scalars().all()}

        availability = []
        for room in rooms:
            slots = [
                SlotAvailability(
                    slot_id=slot.id,
                    start_time=slot.start_time,
                    end_time=slot.end_time,
                    is_available=slot.id not in booked_slot_ids,
                )
                for slot in sorted(room.slots, key=lambda s: s.start_time)
            ]
            availability.append(
                RoomAvailability(
                    room_id=room.id,
                    room_name=room.name,
                    date=booking_date,
                    slots=slots,
                )
            )
        return availability

    async def create_booking(self, data: BookingCreate, current_user: User) -> Booking:
        # Verify slot exists
        slot_result = await self.session.execute(
            select(TimeSlot).where(TimeSlot.id == data.slot_id)
        )
        slot = slot_result.scalar_one_or_none()
        if not slot:
            raise NotFoundError("Time slot not found")

        # Check for conflict
        existing = await self.session.execute(
            select(Booking).where(
                Booking.slot_id == data.slot_id,
                Booking.booking_date == data.booking_date,
            )
        )
        if existing.scalar_one_or_none():
            raise ConflictError("This slot is already booked for the selected date")

        booking = Booking(
            slot_id=data.slot_id,
            user_id=current_user.id,
            booking_date=data.booking_date,
        )
        self.session.add(booking)
        await self.session.commit()
        await self.session.refresh(booking)

        # Reload with relations
        result = await self.session.execute(
            select(Booking)
            .where(Booking.id == booking.id)
            .options(
                selectinload(Booking.slot),
                selectinload(Booking.user),
            )
        )
        return result.scalar_one()

    async def get_my_bookings(self, current_user: User) -> list[Booking]:
        result = await self.session.execute(
            select(Booking)
            .where(Booking.user_id == current_user.id)
            .options(selectinload(Booking.slot), selectinload(Booking.user))
        )
        return list(result.scalars().all())

    async def cancel_booking(self, booking_id: int, current_user: User) -> None:
        result = await self.session.execute(
            select(Booking).where(Booking.id == booking_id)
        )
        booking = result.scalar_one_or_none()
        if not booking:
            raise NotFoundError("Booking not found")

        # Employees can only cancel their own bookings
        if current_user.role == UserRole.employee and booking.user_id != current_user.id:
            raise ForbiddenError("You can only cancel your own bookings")

        await self.session.delete(booking)
        await self.session.commit()

    async def get_all_bookings(self) -> list[Booking]:
        result = await self.session.execute(
            select(Booking).options(
                selectinload(Booking.slot), selectinload(Booking.user)
            )
        )
        return list(result.scalars().all())
