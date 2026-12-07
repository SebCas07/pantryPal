#Recipe suggestions from TheMealDB, based on what's in the pantry. 
import time
import requests
from flask import Blueprint, current_app, jsonify
from .models import Item, expiry_status

recipes_api = Blueprint("recipes", __name__)

MEALDB = "https://www.themealdb.com/api/json/v1/1"
#how many pantry items we look up per request
MAX_INGREDIENTS = 10
#how many recipes we return
MAX_RESULTS = 12 
#themealDB data rarely changes
CACHE_SECONDS = 3600
#how mcuh each pantry item counts toward a recipe's score, by expiry 
#Anything not listed (fresh, not date) counts 1 
WEIGHTS = { "use_soon": 3, "this_week": 2} 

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
    if " " in name.strip(): 
        candidates.append(name.strip().split()[-1])
    for candidate in candidates: 
        meals = _get("filter.php", i=candidate.replace(" ", "_")).get("meals") or []
        if meals: 
            return meals
    return []

@recipes_api.get("/recipes/suggestions")
def suggestions(): 
    """Recipes ranked so the ones using soon-to-expire items come first"""
    use_soon_days = current_app.config["USE_SOON_DAYS"]
    candidates = Item.query.filter(Item.quantity > 0 ). order_by(
        Item.expiration_date.is_(None), Item.expiration_date

    ).all()

    #Skip expired food
    items = []
    for item in candidates: 
        status = expiry_status(item.days_until_expiry(), use_soon_days)
        if status != "expired": 
            items.append((item, status))
    items = items[:MAX_INGREDIENTS]

    found = {}
    try: 
        for item, status in items: 
            for meal in meals_with_ingredients(item.name): 
                entry = found.setdefault(meal["idMeal"], {
                    "id": meal["idMeal"],
                    "name": meal["strMeal"], 
                    "thumbnail": meal["strMealThumb"],
                    "uses":[],
                    "uses_expiring": [],
                    "score": 0,

                })
                if item.name not in entry["uses"]: 
                    entry["uses"].append(item.name)
                    entry["score"] += WEIGHTS.get(status, 1)
                    if status == "use_soon": 
                        entry["uses_expiring"].append(item.name)

    except MealDBError: 
        return jsonify(error = "Recipe service is unavailable. Try again in a minute"), 502
    ranked = sorted(found.values(), key = lambda r: (-r ["score"], -len(r["uses"]), r["name"]))
    return jsonify(ranked[:MAX_RESULTS])
