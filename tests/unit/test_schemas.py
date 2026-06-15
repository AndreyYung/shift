import pytest
from datetime import time

from pydantic import ValidationError

from app.schemas.schemas import TimeSlotCreate, UserCreate, BookingCreate
from datetime import date


class TestTimeSlotCreate:
    def test_valid_slot(self):
        slot = TimeSlotCreate(start_time=time(9, 0), end_time=time(11, 0))
        assert slot.start_time < slot.end_time

    def test_end_before_start_raises(self):
        with pytest.raises(ValidationError):
            TimeSlotCreate(start_time=time(11, 0), end_time=time(9, 0))

    def test_equal_times_raises(self):
        with pytest.raises(ValidationError):
            TimeSlotCreate(start_time=time(9, 0), end_time=time(9, 0))


class TestUserCreate:
    def test_valid_user(self):
        u = UserCreate(username="alice", email="alice@example.com", password="pass123")
        assert u.username == "alice"

    def test_invalid_email_raises(self):
        with pytest.raises(ValidationError):
            UserCreate(username="alice", email="not-an-email", password="pass")


class TestBookingCreate:
    def test_valid_booking(self):
        b = BookingCreate(slot_id=1, booking_date=date(2025, 12, 25))
        assert b.slot_id == 1
