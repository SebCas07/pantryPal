def add_pantry_item(client, **fields):
    payload = {"name": "Milk", "quantity": 1, "unit": "carton", "category": "dairy"}
    payload.update(fields)
    return client.post("/api/items", json=payload).get_json()


def test_zero_quantity_adds_item_to_shopping_list(client):
    pantry_item = add_pantry_item(client)

    response = client.put(
        f"/api/items/{pantry_item['id']}",
        json={"quantity": 0},
    )

    assert response.status_code == 200
    shopping_items = client.get("/api/shopping-list").get_json()
    assert shopping_items == [
        {
            "id": 1,
            "name": "Milk",
            "quantity": 1,
            "unit": "carton",
            "category": "dairy",
            "source": "auto",
            "pantry_item_id": pantry_item["id"],
        }
    ]


def test_repeated_zero_quantity_update_does_not_duplicate_entry(client):
    pantry_item = add_pantry_item(client)
    item_url = f"/api/items/{pantry_item['id']}"

    client.put(item_url, json={"quantity": 0})
    client.put(item_url, json={"quantity": 0})

    assert len(client.get("/api/shopping-list").get_json()) == 1


def test_positive_quantity_does_not_add_shopping_item(client):
    pantry_item = add_pantry_item(client)

    response = client.put(
        f"/api/items/{pantry_item['id']}",
        json={"quantity": 2},
    )

    assert response.status_code == 200
    assert client.get("/api/shopping-list").get_json() == []


def test_add_manual_shopping_item(client):
    response = client.post(
        "/api/shopping-list",
        json={
            "name": "  Apples  ",
            "quantity": 3,
            "unit": "bags",
            "category": "produce",
        },
    )

    assert response.status_code == 201
    assert response.get_json() == {
        "id": 1,
        "name": "Apples",
        "quantity": 3,
        "unit": "bags",
        "category": "produce",
        "source": "manual",
        "pantry_item_id": None,
    }


def test_manual_shopping_item_rejects_invalid_fields(client):
    response = client.post(
        "/api/shopping-list",
        json={"name": " ", "quantity": 0, "category": "toys"},
    )

    assert response.status_code == 400
    errors = response.get_json()["errors"]
    assert {"name", "quantity", "category"} <= errors.keys()


def test_manual_shopping_item_rejects_case_insensitive_duplicate(client):
    client.post("/api/shopping-list", json={"name": "Apples"})

    response = client.post("/api/shopping-list", json={"name": " apples "})

    assert response.status_code == 409
    assert "name" in response.get_json()["errors"]
    assert len(client.get("/api/shopping-list").get_json()) == 1


def test_delete_shopping_item(client):
    entry = client.post(
        "/api/shopping-list",
        json={"name": "Apples"},
    ).get_json()

    response = client.delete(f"/api/shopping-list/{entry['id']}")

    assert response.status_code == 204
    assert client.get("/api/shopping-list").get_json() == []


def test_get_shopping_list_returns_items_sorted_by_name(client):
    client.post(
        "/api/shopping-list",
        json={"name": "Zucchini", "quantity": 2, "unit": "each"},
    )
    client.post(
        "/api/shopping-list",
        json={"name": "Apples", "quantity": 3, "category": "produce"},
    )

    response = client.get("/api/shopping-list")

    assert response.status_code == 200
    assert response.get_json() == [
        {
            "id": 2,
            "name": "Apples",
            "quantity": 3,
            "unit": None,
            "category": "produce",
            "source": "manual",
            "pantry_item_id": None,
        },
        {
            "id": 1,
            "name": "Zucchini",
            "quantity": 2,
            "unit": "each",
            "category": "other",
            "source": "manual",
            "pantry_item_id": None,
        },
    ]
