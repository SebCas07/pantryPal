#Recipe suggestions from TheMealDB, based on what's in the pantry. 
import time
import requests
from flask import Blueprint, jsonify
from .models import Item

recipes_api = Blueprint("recipes", __name__)

MEALDB = "https://www.themealdb.come/api/json/v1/1"
#how many pantry items we look up per request
MAX_INGREDIENTS = 10
#how many recipes we return
MAX_RESULTS = 12 
#themealDB data rarely changes
CACHE_SECONDS = 3600

_cache = {}

class MealDBError(Exception): 
    """ThemealDB could not be reached or returned something unexpected"""

def _get(endpoint, **params): 
    """GET a TheMealDB endpoint, with a simple in-memory cache."""
    key = (endpoint, tuple(sorted(params.items())))
    hit = _cache.get(key)
    if hit and time.time() - hit[0] < CACHE_SECONDS: 
        return hit[1]
    try: 
        res = requests.get(f"{MEALDB}/{endpoint}", params = params, timeout=5)
        res.raise_for_status()
        data = res.json()
    except (requests.RequestException, ValueError) as err: 
        raise MealDBError(str(err)) from err 
    _cache[key] = (time.time(), data)
    return data

def meals_with_ingredients(name): 
    """Meals that use an ingredient. Tries the full name, then its last word
    ('Whole Milk' -> 'Milk'), because TheMealDB uses short ingredient names."""
    candidates = [name.strip()] 
    if "" in name.strip(): 
        candidates.append(name.strip().split()[-1])
    for candidate in candidates: 
        meals = _get("filter.php", i = candidate.replace("", "_")).get("meals") or []
        if meals: 
            return meals
    return []

@recipes_api.get("/recipes/suggestions")
def suggestions(): 
    """Recipes ranked by how many pantry items they use."""
    items = Item.query.filter(Item.quantity > 0 ). order_by(
        Item.expiration_date.is_(None), Item.expiration_date

    ).limit(MAX_INGREDIENTS).all()

    found = {}
    try: 
        for item in items: 
            for meal in meals_with_ingredients(item.name): 
                entry = found.setdefault(meal["idMeal"], {
                    "id": meal["idMeal"],
                    "name": meal["strMeal"], 
                    "thumbnail": meal["strMealThumb"],
                    "uses":[]

                })
                if item.name not in entry["uses"]: 
                    entry["uses"].append(item.name)
    except MealDBError: 
        return jsonify(error = "Recipe service is unavailable. Try again in a minute"), 502
    ranked = sorted(found.values(), key = lambda r: (-len(r["uses"]), r["name"]))
    return jsonify(ranked[:MAX_RESULTS])
