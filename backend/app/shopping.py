"""Shopping-list API and automatic pantry-to-shopping-list updates."""

from datetime import date

from flask import Blueprint, current_app, jsonify, request
from sqlalchemy import func

from .models import CATEGORIES, Item, ShoppingItem, db

shopping_api = Blueprint("shopping", __name__)


def add_if_used_up(item):
    """Add an automatic shopping entry when a pantry item reaches zero."""
    if not item.is_low_stock():
        return None

    existing = ShoppingItem.query.filter(
        ShoppingItem.source == "auto",
        func.lower(ShoppingItem.name) == item.name.lower(),
    ).first()
    if existing:
        return

    db.session.add(
        ShoppingItem(
            name=item.name,
            quantity=1,
            unit=item.unit,
            category=item.category,
            source="auto",
            pantry_item_id=item.id,
        )
    )


@shopping_api.get("/shopping-list")
def list_shopping_items():
    items = ShoppingItem.query.order_by(ShoppingItem.name).all()
    return jsonify([item.to_dict() for item in items])

@shopping_api.post("/shopping-list")
def add_shopping_item(): 
    """PAN-16: add your own item to the shopping list."""
    data = request.get_json(silent = True) or {}
    errors = {}

    name = (data.get("name") or "").strip()
    if not name: 
        errors["name"] = "Name is required."
    elif len(name) > 120: 
        errors["name"] = "Name must be 120 characters or fewer."

    try: 
        quantity = float(data.get("quantity", 1))
        if quantity <= 0: 
            raise ValueError
    except (TypeError, ValueError): 
        errors["quantity"] = "Quantity must be a number greater than 0"

    category = (data.get("category") or "other").lower()
    if category not in CATEGORIES: 
        errors["category"] = f"Category must be one of: {', '.join(CATEGORIES)}"

    if errors: 
        return jsonify(errors = errors), 400

    duplicate = ShoppingItem.query.filter(func.lower(ShoppingItem.name) == name.lower()).first()
    if duplicate: 
        return jsonify(errors = {"name": f"{duplicate.name} is alread yon your list"}),409

    entry = ShoppingItem(
        name=name, 
        quantity=quantity,
        unit=(data.get("unit") or "").strip() or None, 
        category=category, 
        source="manual", 
    )
    db.session.add(entry)
    db.session.commit()
    return jsonify(entry.to_dict()), 201

@shopping_api.delete("/shopping-list/<int:entry_id>")
def remove_shopping_item(entry_id): 
    """PAN-16: remove something you no longer need to buy"""
    entry = db.get_or_404(ShoppingItem,entry_id)
    db.session.delete(entry)
    db.session.commit()
    return "", 204

@shopping_api.post("/shopping-list/<int:entry_id>/purchase")
def purchase_shopping_item(entry_id): 
    """PAN-17: Check an item off and moe it into the pantry. 
        restcoks the pantry item it came from (or one with the same name), or
        creastes a new pantry item. Optional JSON body: {"expiration_date":"YYYY-MM-DD"}"""

    entry = db.get_or_404(ShoppingItem, entry_id) 
    data = request.get_json(silent = True) or {}

    expiration = None
    raw_date = data.get("expiration_date")
    if raw_date: 
        try: 
            expiration = date.fromisoformat(raw_date)
        except (TypeError, ValueError): 
            return jsonify(errros = {"expiraiton_date": "Use the format YYYY-MM-DD."}), 400

    item = None
    if entry.pantry_item_id: 
        item = db.session.get(Item, entry.pantry_item_id)
    if item is None: 
        item = Item.query.filter(func.lower(Item.name) == entry.name.lower()).first()

    if item: 
        item.quantity = (item.quantity or 0) + entry.quantity
        #new stock means the old date no longer applies 
        item.expiration_date = expiration
    else: 
        item = Item (
            name = entry.name, 
            quantity = entry.quantity, 
            unit = entry.unit, 
            category = entry.category, 
            expiration_date = expiration, 
        )
        db.session.add(item)

    db.session.delete(entry)
    db.session.commit()
    return jsonify (item = item.to_dict(current_app.config["USE_SOON_DAYS"]), remove_id = entry_id)

        