import app.recipes as recipes


FAKE_MEALS = {
    "milk": [
        {
            "idMeal": "1",
            "strMeal": "Pancakes",
            "strMealThumb": "https://fake.test/pancakes.jpg",
        }
    ],
    "egg": [
        {
            "idMeal": "1",
            "strMeal": "Pancakes",
            "strMealThumb": "https://fake.test/pancakes.jpg",
        },
        {
            "idMeal": "2",
            "strMeal": "Omelette",
            "strMealThumb": "https://fake.test/omelette.jpg",
        },
    ],
}

def add(client, name, quantity=1):
    return client.post(
        "/api/items",
        json={"name": name, "quantity": quantity, "category": "other"},
    )


def fake_mealdb(monkeypatch):
    def fake_get(endpoint, **params):
        return {
            "meals": FAKE_MEALS.get(params.get("i", "").lower())
        }

    monkeypatch.setattr(recipes, "_get", fake_get)
    recipes._cache.clear()


def test_recipe_suggestions_rank_by_number_of_pantry_items(client, monkeypatch):
    fake_mealdb(monkeypatch)
    add(client, "Milk")
    add(client, "Egg")
    add(client, "Salt", quantity=0)

    response = client.get("/api/recipes/suggestions")

    assert response.status_code == 200
    suggestions = response.get_json()
    assert suggestions[0]["name"] == "Pancakes"
    assert set(suggestions[0]["uses"]) == {"Milk", "Egg"}
    assert suggestions[1]["name"] == "Omelette"
    assert suggestions[1]["uses"] == ["Egg"]


def test_recipe_suggestions_return_empty_when_no_meals_match(client, monkeypatch):
    fake_mealdb(monkeypatch)
    add(client, "Rice")

    response = client.get("/api/recipes/suggestions")

    assert response.status_code == 200
    assert response.get_json() == []


def test_recipe_service_error_is_reported(client, monkeypatch):
    add(client, "Milk")

    def fail(_endpoint, **_params):
        raise recipes.MealDBError("unreachable")

    monkeypatch.setattr(recipes, "_get", fail)

    response = client.get("/api/recipes/suggestions")

    assert response.status_code == 502
    assert response.get_json()["error"] == (
        "Recipe service is unavailable. Try again in a minute"
    )
