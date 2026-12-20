import pytest

from app.main import CARTS, app


@pytest.fixture
def client():
    CARTS.clear()
    app.config["TESTING"] = True
    return app.test_client()


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_list_products(client):
    res = client.get("/products")
    assert res.status_code == 200
    assert len(res.get_json()) == 3


def test_add_item_and_total(client):
    client.post("/cart/alice/items", json={"product_id": 1, "quantity": 2})
    res = client.post("/cart/alice/items", json={"product_id": 3})
    assert res.status_code == 201
    assert res.get_json()["total"] == 74.48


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
