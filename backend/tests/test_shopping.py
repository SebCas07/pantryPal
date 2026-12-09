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
