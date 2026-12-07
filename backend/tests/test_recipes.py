import app.recipes as recipes
from datetime import date, timedelta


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
    "chicken": [
        {
            "idMeal": "3",
            "strMeal": "Chicken Rice Bowl",
            "strMealThumb": "https://fake.test/chicken-rice-bowl.jpg",
        },
        {
            "idMeal": "4",
            "strMeal": "Chicken Curry",
            "strMealThumb": "https://fake.test/chicken-curry.jpg",
        },
    ],
    "rice": [
        {
            "idMeal": "3",
            "strMeal": "Chicken Rice Bowl",
            "strMealThumb": "https://fake.test/chicken-rice-bowl.jpg",
        },
        {
            "idMeal": "5",
            "strMeal": "Rice Pudding",
            "strMealThumb": "https://fake.test/rice-pudding.jpg",
        },
    ],
}


def add(client, name, quantity=1, **fields):
    payload = {"name": name, "quantity": quantity, "category": "other"}
    payload.update(fields)
    return client.post(
        "/api/items",
        json=payload,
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
    add(client, "Salt")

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

def days_from_now(n): 
    return (date.today() + timedelta(days = n)).isoformat()

def test_recipes_using_expiring_items_come_first(client, monkeypatch):
    fake_mealdb(monkeypatch)
    add(client, "Chicken", expiration_date = days_from_now(30))
    add(client, "Rice", expiration_date = days_from_now(1))
    body = client.get("/api/recipes/suggestions").get_json()
    assert [recipe["name"] for recipe in body] == [
        "Chicken Rice Bowl",
        "Rice Pudding",
        "Chicken Curry",
    ]
    assert body[0]["uses_expiring"] == ["Rice"]
    assert body[1]["uses_expiring"] == ["Rice"]
    assert body[2]["uses_expiring"] == []


def test_expired_items_are_not_suggested(client, monkeypatch):
    fake_mealdb(monkeypatch)
    add(client, "Milk", expiration_date = days_from_now(-1))
    assert client.get("/api/recipes/suggestions").get_json() == []
