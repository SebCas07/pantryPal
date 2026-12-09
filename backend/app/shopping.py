"""Shopping-list API and automatic pantry-to-shopping-list updates."""

from flask import Blueprint, jsonify
from sqlalchemy import func

from .models import ShoppingItem, db

shopping_api = Blueprint("shopping", __name__)


def add_if_used_up(item):
    """Add an automatic shopping entry when a pantry item reaches zero."""
    if item.quantity > 0:
        return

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
