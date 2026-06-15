import pytest
from tests.integration.conftest import auth_headers, register_and_login


@pytest.mark.asyncio
async def test_admin_can_create_room(client):
    token = await register_and_login(client, "admin1", "pass", "admin")
    resp = await client.post("/api/v1/rooms/", json={"name": "Boardroom", "capacity": 10},
                             headers=auth_headers(token))
    assert resp.status_code == 201
    assert resp.json()["name"] == "Boardroom"


@pytest.mark.asyncio
async def test_employee_cannot_create_room(client):
    token = await register_and_login(client, "emp1", "pass", "employee")
    resp = await client.post("/api/v1/rooms/", json={"name": "Room X", "capacity": 5},
                             headers=auth_headers(token))
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_list_rooms_requires_auth(client):
    resp = await client.get("/api/v1/rooms/")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_list_rooms(client):
    admin_token = await register_and_login(client, "admin2", "pass", "admin")
    await client.post("/api/v1/rooms/", json={"name": "Room A"}, headers=auth_headers(admin_token))
    await client.post("/api/v1/rooms/", json={"name": "Room B"}, headers=auth_headers(admin_token))

    emp_token = await register_and_login(client, "emp2", "pass", "employee")
    resp = await client.get("/api/v1/rooms/", headers=auth_headers(emp_token))
    assert resp.status_code == 200
    assert len(resp.json()) == 2


@pytest.mark.asyncio
async def test_admin_can_add_slot(client):
    token = await register_and_login(client, "admin3", "pass", "admin")
    room_resp = await client.post("/api/v1/rooms/", json={"name": "Conference"},
                                  headers=auth_headers(token))
    room_id = room_resp.json()["id"]

    slot_resp = await client.post(f"/api/v1/rooms/{room_id}/slots",
                                  json={"start_time": "09:00:00", "end_time": "11:00:00"},
                                  headers=auth_headers(token))
    assert slot_resp.status_code == 201
    assert slot_resp.json()["start_time"] == "09:00:00"


@pytest.mark.asyncio
async def test_duplicate_room_name(client):
    token = await register_and_login(client, "admin4", "pass", "admin")
    await client.post("/api/v1/rooms/", json={"name": "Unique"}, headers=auth_headers(token))
    resp = await client.post("/api/v1/rooms/", json={"name": "Unique"}, headers=auth_headers(token))
    assert resp.status_code == 409
