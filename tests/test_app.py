import pytest
from sqlalchemy import delete

from app.db import CartItem, SessionLocal
from app.main import app


@pytest.fixture
def client():
    with SessionLocal() as session:
        session.execute(delete(CartItem))
        session.commit()
    app.config["TESTING"] = True
    return app.test_client()


def test_health_reports_database(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok", "database": "up"}


def test_list_products(client):
    res = client.get("/products")
    assert res.status_code == 200
    assert len(res.get_json()) == 10


def test_add_item_and_total(client):
    client.post("/cart/alice/items", json={"product_id": 1, "quantity": 2})
    res = client.post("/cart/alice/items", json={"product_id": 3})
    assert res.status_code == 201
    assert res.get_json()["total"] == 74.48


def test_cart_is_persisted_between_requests(client):
    client.post("/cart/bob/items", json={"product_id": 2, "quantity": 3})
    res = client.get("/cart/bob")
    assert res.get_json()["items"][0]["quantity"] == 3
    assert res.get_json()["total"] == 179.97


def test_carts_are_separate_per_user(client):
    client.post("/cart/alice/items", json={"product_id": 1})
    res = client.get("/cart/bob")
    assert res.get_json()["items"] == []


def test_add_unknown_product(client):
    res = client.post("/cart/alice/items", json={"product_id": 99})
    assert res.status_code == 404


def test_add_invalid_quantity(client):
    res = client.post("/cart/alice/items", json={"product_id": 1, "quantity": 0})
    assert res.status_code == 400


def test_remove_item(client):
    client.post("/cart/alice/items", json={"product_id": 2})
    res = client.delete("/cart/alice/items/2")
    assert res.status_code == 200
    assert res.get_json()["items"] == []


def test_remove_missing_item(client):
    res = client.delete("/cart/alice/items/2")
    assert res.status_code == 404
