from datetime import date, time
from typing import Optional

from pydantic import BaseModel, EmailStr, field_validator

from app.models.models import UserRole



class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: Optional[str] = None

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: UserRole = UserRole.employee


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    role: UserRole
    is_active: bool

    model_config = {"from_attributes": True}




class TimeSlotOut(BaseModel):
    id: int
    start_time: time
    end_time: time

    model_config = {"from_attributes": True}







class TimeSlotCreate(BaseModel):
    start_time: time
    end_time: time

    @field_validator("end_time")
    @classmethod
    def end_after_start(cls, v, info):
        if "start_time" in info.data and v <= info.data["start_time"]:
            raise ValueError("end_time must be after start_time")
        return v


class RoomCreate(BaseModel):
    name: str
    description: Optional[str] = None
    capacity: int = 1


class RoomOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    capacity: int
    slots: list[TimeSlotOut] = []

    model_config = {"from_attributes": True}



class BookingCreate(BaseModel):
    slot_id: int
    booking_date: date


class BookingOut(BaseModel):
    id: int
    booking_date: date
    slot: TimeSlotOut
    user: UserOut

    model_config = {"from_attributes": True}



class SlotAvailability(BaseModel):
    slot_id: int
    start_time: time
    end_time: time
    is_available: bool


class RoomAvailability(BaseModel):
    room_id: int
    room_name: str
    date: date
    slots: list[SlotAvailability]
