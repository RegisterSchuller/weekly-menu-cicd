from fastapi.testclient import TestClient

from app.main import app, reset_storage

client = TestClient(app)


def setup_function() -> None:
    reset_storage()


def test_health() -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_add_get_and_filter_menu() -> None:
    r1 = client.post(
        "/api/menu",
        json={"day": "monday", "meal": "breakfast", "dish_name": "Каша", "calories": 300},
    )
    assert r1.status_code == 201
    created = r1.json()
    assert created["id"] == 1
    assert created["dish_name"] == "Каша"

    r2 = client.post(
        "/api/menu",
        json={"day": "tuesday", "meal": "lunch", "dish_name": "Суп", "calories": 420},
    )
    assert r2.status_code == 201

    all_items = client.get("/api/menu")
    assert all_items.status_code == 200
    assert len(all_items.json()) == 2

    monday_items = client.get("/api/menu", params={"day": "monday"})
    assert monday_items.status_code == 200
    assert len(monday_items.json()) == 1
    assert monday_items.json()[0]["dish_name"] == "Каша"


def test_delete_menu_item_and_not_found() -> None:
    created = client.post(
        "/api/menu",
        json={"day": "friday", "meal": "dinner", "dish_name": "Паста", "calories": 550},
    ).json()

    item_id = created["id"]
    del_resp = client.delete(f"/api/menu/{item_id}")
    assert del_resp.status_code == 204

    missing_resp = client.delete(f"/api/menu/{item_id}")
    assert missing_resp.status_code == 404


def test_reject_blank_dish_name() -> None:
    resp = client.post(
        "/api/menu",
        json={"day": "sunday", "meal": "breakfast", "dish_name": "   ", "calories": 200},
    )
    assert resp.status_code == 400
