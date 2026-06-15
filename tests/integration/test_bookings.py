import pytest
from tests.integration.conftest import auth_headers, register_and_login


async def setup_room_with_slot(client, admin_token: str) -> tuple[int, int]:
    """Helper: create room + slot, return (room_id, slot_id)."""
    room_resp = await client.post("/api/v1/rooms/", json={"name": "Meeting Room", "capacity": 8},
                                  headers=auth_headers(admin_token))
    room_id = room_resp.json()["id"]
    slot_resp = await client.post(f"/api/v1/rooms/{room_id}/slots",
                                  json={"start_time": "10:00:00", "end_time": "12:00:00"},
                                  headers=auth_headers(admin_token))
    slot_id = slot_resp.json()["id"]
    return room_id, slot_id


@pytest.mark.asyncio
async def test_check_availability(client):
    admin_token = await register_and_login(client, "admin_av", "pass", "admin")
    emp_token = await register_and_login(client, "emp_av", "pass", "employee")
    await setup_room_with_slot(client, admin_token)

    resp = await client.get("/api/v1/bookings/availability?booking_date=2025-12-01",
                            headers=auth_headers(emp_token))
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["slots"][0]["is_available"] is True


@pytest.mark.asyncio
async def test_create_booking(client):
    admin_token = await register_and_login(client, "admin_cb", "pass", "admin")
    emp_token = await register_and_login(client, "emp_cb", "pass", "employee")
    _, slot_id = await setup_room_with_slot(client, admin_token)

    resp = await client.post("/api/v1/bookings/",
                             json={"slot_id": slot_id, "booking_date": "2025-12-02"},
                             headers=auth_headers(emp_token))
    assert resp.status_code == 201
    assert resp.json()["booking_date"] == "2025-12-02"


@pytest.mark.asyncio
async def test_double_booking_conflict(client):
    admin_token = await register_and_login(client, "admin_db", "pass", "admin")
    emp1_token = await register_and_login(client, "emp_db1", "pass", "employee")
    emp2_token = await register_and_login(client, "emp_db2", "pass", "employee")
    _, slot_id = await setup_room_with_slot(client, admin_token)

    payload = {"slot_id": slot_id, "booking_date": "2025-12-03"}
    r1 = await client.post("/api/v1/bookings/", json=payload, headers=auth_headers(emp1_token))
    r2 = await client.post("/api/v1/bookings/", json=payload, headers=auth_headers(emp2_token))
    assert r1.status_code == 201
    assert r2.status_code == 409


@pytest.mark.asyncio
async def test_employee_sees_only_own_bookings(client):
    admin_token = await register_and_login(client, "admin_my", "pass", "admin")
    emp1_token = await register_and_login(client, "emp_my1", "pass", "employee")
    emp2_token = await register_and_login(client, "emp_my2", "pass", "employee")
    _, slot_id = await setup_room_with_slot(client, admin_token)

    # Add another slot for emp2
    room_resp = await client.post("/api/v1/rooms/", json={"name": "Room2"},
                                  headers=auth_headers(admin_token))
    room_id2 = room_resp.json()["id"]
    slot2_resp = await client.post(f"/api/v1/rooms/{room_id2}/slots",
                                   json={"start_time": "13:00:00", "end_time": "15:00:00"},
                                   headers=auth_headers(admin_token))
    slot_id2 = slot2_resp.json()["id"]

    await client.post("/api/v1/bookings/", json={"slot_id": slot_id, "booking_date": "2025-12-04"},
                      headers=auth_headers(emp1_token))
    await client.post("/api/v1/bookings/", json={"slot_id": slot_id2, "booking_date": "2025-12-04"},
                      headers=auth_headers(emp2_token))

    resp = await client.get("/api/v1/bookings/my", headers=auth_headers(emp1_token))
    assert resp.status_code == 200
    assert len(resp.json()) == 1


@pytest.mark.asyncio
async def test_employee_cannot_cancel_others_booking(client):
    admin_token = await register_and_login(client, "admin_cc", "pass", "admin")
    emp1_token = await register_and_login(client, "emp_cc1", "pass", "employee")
    emp2_token = await register_and_login(client, "emp_cc2", "pass", "employee")
    _, slot_id = await setup_room_with_slot(client, admin_token)

    # emp1 creates booking
    booking_resp = await client.post("/api/v1/bookings/",
                                     json={"slot_id": slot_id, "booking_date": "2025-12-05"},
                                     headers=auth_headers(emp1_token))
    booking_id = booking_resp.json()["id"]

    # emp2 tries to cancel
    resp = await client.delete(f"/api/v1/bookings/{booking_id}", headers=auth_headers(emp2_token))
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_employee_can_cancel_own_booking(client):
    admin_token = await register_and_login(client, "admin_co", "pass", "admin")
    emp_token = await register_and_login(client, "emp_co", "pass", "employee")
    _, slot_id = await setup_room_with_slot(client, admin_token)

    booking_resp = await client.post("/api/v1/bookings/",
                                     json={"slot_id": slot_id, "booking_date": "2025-12-06"},
                                     headers=auth_headers(emp_token))
    booking_id = booking_resp.json()["id"]

    resp = await client.delete(f"/api/v1/bookings/{booking_id}", headers=auth_headers(emp_token))
    assert resp.status_code == 204


@pytest.mark.asyncio
async def test_admin_can_cancel_any_booking(client):
    admin_token = await register_and_login(client, "admin_ca", "pass", "admin")
    emp_token = await register_and_login(client, "emp_ca", "pass", "employee")
    _, slot_id = await setup_room_with_slot(client, admin_token)

    booking_resp = await client.post("/api/v1/bookings/",
                                     json={"slot_id": slot_id, "booking_date": "2025-12-07"},
                                     headers=auth_headers(emp_token))
    booking_id = booking_resp.json()["id"]

    resp = await client.delete(f"/api/v1/bookings/{booking_id}", headers=auth_headers(admin_token))
    assert resp.status_code == 204


@pytest.mark.asyncio
async def test_admin_all_bookings(client):
    admin_token = await register_and_login(client, "admin_all", "pass", "admin")
    emp_token = await register_and_login(client, "emp_all", "pass", "employee")
    _, slot_id = await setup_room_with_slot(client, admin_token)

    await client.post("/api/v1/bookings/",
                      json={"slot_id": slot_id, "booking_date": "2025-12-08"},
                      headers=auth_headers(emp_token))

    resp = await client.get("/api/v1/bookings/", headers=auth_headers(admin_token))
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


@pytest.mark.asyncio
async def test_employee_cannot_access_all_bookings(client):
    emp_token = await register_and_login(client, "emp_noadmin", "pass", "employee")
    resp = await client.get("/api/v1/bookings/", headers=auth_headers(emp_token))
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_slot_becomes_unavailable_after_booking(client):
    admin_token = await register_and_login(client, "admin_slot", "pass", "admin")
    emp_token = await register_and_login(client, "emp_slot", "pass", "employee")
    _, slot_id = await setup_room_with_slot(client, admin_token)

    await client.post("/api/v1/bookings/",
                      json={"slot_id": slot_id, "booking_date": "2025-12-09"},
                      headers=auth_headers(emp_token))

    resp = await client.get("/api/v1/bookings/availability?booking_date=2025-12-09",
                            headers=auth_headers(emp_token))
    assert resp.status_code == 200
    slots = resp.json()[0]["slots"]
    booked = next(s for s in slots if s["slot_id"] == slot_id)
    assert booked["is_available"] is False
