from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(f"sqlite:///{tmp_path / 'bookings.db'}")) as client:
        yield client


@pytest.fixture
def booking():
    return {
        "name": "Ян",
        "phone": "+79990001122",
        "booking_date": date.today().isoformat(),
        "booking_time": "12:00:00",
        "guests": 1,
    }


def test_cancelled_booking_keeps_its_record_and_releases_the_slot(client, booking):
    for method in (client.get, client.delete):
        missing = method("/bookings/1")
        assert missing.status_code == 404
        assert missing.json() == {"detail": "Booking not found"}

    created = client.post("/bookings", json=booking)
    assert created.status_code == 201
    active = created.json()
    assert isinstance(active["id"], int)
    assert active == {**booking, "id": active["id"], "status": "active"}

    other_guest = {**booking, "name": "Ольга"}
    conflict = client.post("/bookings", json=other_guest)
    assert conflict.status_code == 409
    assert conflict.json() == {"detail": "Slot is already booked"}

    url = f"/bookings/{active['id']}"
    cancelled = client.delete(url)
    assert cancelled.status_code == 200
    assert cancelled.json() == {**active, "status": "cancelled"}

    replacement = client.post("/bookings", json=other_guest)
    assert replacement.status_code == 201
    assert replacement.json()["id"] != active["id"]
    assert replacement.json()["status"] == "active"
    original = client.get(url)
    assert original.status_code == 200
    assert original.json() == cancelled.json()
    assert cancelled.json() in client.get("/bookings").json()


def test_list_returns_all_bookings_or_only_the_requested_date(client, booking):
    last_date = (date.today() + timedelta(days=30)).isoformat()
    later = {**booking, "booking_date": last_date, "name": "А" * 50, "guests": 10}
    bookings = [booking, {**booking, "booking_time": "22:00:00"}, later]
    ids = []
    for payload in bookings:
        result = client.post("/bookings", json=payload)
        assert result.status_code == 201
        ids.append(result.json()["id"])

    all_bookings = client.get("/bookings")
    assert all_bookings.status_code == 200
    assert sorted(row["id"] for row in all_bookings.json()) == sorted(ids)
    filtered = client.get("/bookings", params={"date": last_date})
    assert filtered.status_code == 200
    assert [row["id"] for row in filtered.json()] == [ids[-1]]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", "Я"),
        ("name", "А" * 51),
        ("phone", "89990001122"),
        ("phone", "+7999000112"),
        ("booking_date", -1),
        ("booking_date", 31),
        ("booking_time", "11:00"),
        ("booking_time", "23:00"),
        ("booking_time", "12:30"),
        ("booking_time", "12:00:01"),
        ("booking_time", "12:00:00.0000001"),
        ("guests", 0),
        ("guests", 11),
    ],
)
def test_invalid_booking_reports_the_field(client, booking, field, value):
    if field == "booking_date":
        value = (date.today() + timedelta(days=value)).isoformat()
    response = client.post("/bookings", json={**booking, field: value})
    assert response.status_code == 422
    assert ["body", field] in [error["loc"] for error in response.json()["detail"]]
