from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import ConflictError, NotFoundError
from app.models.models import Room, TimeSlot
from app.schemas.schemas import RoomCreate, TimeSlotCreate


class RoomService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(self) -> list[Room]:
        result = await self.session.execute(
            select(Room).options(selectinload(Room.slots))
        )
        return list(result.scalars().all())

    async def get_by_id(self, room_id: int) -> Room:
        result = await self.session.execute(
            select(Room).where(Room.id == room_id).options(selectinload(Room.slots))
        )
        room = result.scalar_one_or_none()
        if not room:
            raise NotFoundError(f"Room {room_id} not found")
        return room

    async def create(self, data: RoomCreate) -> Room:
        result = await self.session.execute(select(Room).where(Room.name == data.name))
        if result.scalar_one_or_none():
            raise ConflictError("Room with this name already exists")
        room = Room(**data.model_dump())
        self.session.add(room)
        await self.session.commit()
        await self.session.refresh(room, ["slots"])
        return room

    async def add_slot(self, room_id: int, data: TimeSlotCreate) -> TimeSlot:
        await self.get_by_id(room_id)
        result = await self.session.execute(
            select(TimeSlot).where(
                TimeSlot.room_id == room_id,
                TimeSlot.start_time == data.start_time,
                TimeSlot.end_time == data.end_time,
            )
        )
        if result.scalar_one_or_none():
            raise ConflictError("Slot already exists for this room")
        slot = TimeSlot(room_id=room_id, **data.model_dump())
        self.session.add(slot)
        await self.session.commit()
        await self.session.refresh(slot)
        return slot

    async def delete_slot(self, room_id: int, slot_id: int) -> None:
        result = await self.session.execute(
            select(TimeSlot).where(TimeSlot.id == slot_id, TimeSlot.room_id == room_id)
        )
        slot = result.scalar_one_or_none()
        if not slot:
            raise NotFoundError("Slot not found")
        await self.session.delete(slot)
        await self.session.commit()
