import pytest


def create(client, payload):
    response = client.post("/wish", json=payload)
    assert response.status_code == 201
    return response.json()


def test_create_wish(client, wish_payload):
    created = create(client, wish_payload)

    assert created["id"] >= 1
    assert created["product"] == wish_payload["product"]
    assert created["priority"] == "Hoch"


def test_create_wish_rejects_invalid_priority(client, wish_payload):
    wish_payload["priority"] = "Extrem"

    assert client.post("/wish", json=wish_payload).status_code == 422


def test_create_wish_rejects_missing_fields(client):
    assert client.post("/wish", json={"product": "Nur ein Name"}).status_code == 422


def test_create_wish_rejects_duplicate_product(client, wish_payload):
    create(client, wish_payload)

    # The unique constraint is not translated into a 409 yet
    assert client.post("/wish", json=wish_payload).status_code == 500
    assert len(client.get("/wishes").json()) == 1


def test_get_wishes_empty(client):
    response = client.get("/wishes")

    assert response.status_code == 200
    assert response.json() == []


def test_get_wish_by_id(client, wish_payload):
    created = create(client, wish_payload)

    response = client.get(f"/wish/by_id/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_get_wish_by_id_not_found(client):
    assert client.get("/wish/by_id/9999").status_code == 404


def test_get_wish_by_name(client, wish_payload):
    created = create(client, wish_payload)

    response = client.get(f"/wish/by_name/{wish_payload['product']}")

    assert response.status_code == 200
    assert response.json() == created


def test_get_wish_by_name_not_found(client):
    assert client.get("/wish/by_name/Unbekannt").status_code == 404


@pytest.mark.parametrize(
    "sort_by, order_by, expected",
    [
        ("product", "ascending", ["A", "B", "C"]),
        ("product", "descending", ["C", "B", "A"]),
        ("price", "ascending", ["B", "C", "A"]),
        ("price", "descending", ["A", "C", "B"]),
    ],
)
def test_get_wishes_sorted(client, wish_payload, sort_by, order_by, expected):
    prices = {"A": 30.0, "B": 10.0, "C": 20.0}
    for name, price in prices.items():
        create(client, {**wish_payload, "product": name, "price": price})

    response = client.get("/wishes", params={"sort_by": sort_by, "order_by": order_by})

    assert response.status_code == 200
    assert [wish["product"] for wish in response.json()] == expected


def test_get_wishes_rejects_invalid_sort(client):
    assert client.get("/wishes", params={"sort_by": "color"}).status_code == 422


def test_update_wish(client, wish_payload):
    created = create(client, wish_payload)
    changed = {**wish_payload, "price": 99.0, "priority": "Niedrig"}

    response = client.put(f"/wish/{created['id']}", json=changed)

    assert response.status_code == 202
    assert response.json()["price"] == 99.0
    assert response.json()["priority"] == "Niedrig"
    assert client.get(f"/wish/by_id/{created['id']}").json()["price"] == 99.0


def test_update_wish_not_found(client, wish_payload):
    assert client.put("/wish/9999", json=wish_payload).status_code == 404


def test_delete_wish_by_id(client, wish_payload):
    created = create(client, wish_payload)

    response = client.delete(f"/wish/by_id/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created
    assert client.get(f"/wish/by_id/{created['id']}").status_code == 404


def test_delete_wish_by_id_not_found(client):
    assert client.delete("/wish/by_id/9999").status_code == 404


def test_delete_wish_by_name(client, wish_payload):
    created = create(client, wish_payload)

    response = client.delete(f"/wish/by_name/{wish_payload['product']}")

    assert response.status_code == 200
    assert response.json() == created
    assert client.get("/wishes").json() == []


def test_delete_wish_by_name_not_found(client):
    assert client.delete("/wish/by_name/Unbekannt").status_code == 404
