"""JSON serialization and reconstruction for MenuItem objects."""
import json
from decimal import Decimal
from pathlib import Path

from .models import MenuItem
from .services import CATEGORIES, MAX_PRICE_CENTS, ServiceError, is_int

DEFAULT_BACKUP_PATH = Path(__file__).resolve().parent.parent / "data" / "menu_backup.json"


def serialize_menu_item(item):
    """Explicitly convert a MenuItem model instance (or store dict) into a JSON-safe dict."""
    if isinstance(item, MenuItem):
        return {
            "id": item.id,
            "name": item.name,
            "category": item.category,
            "price_centavos": int((Decimal(item.price) * Decimal("100")).to_integral_value()),
            "image": item.image,
            "active": bool(item.active),
        }
    return {
        "id": item["id"],
        "name": item["name"],
        "category": item["category"],
        "price_centavos": item["price"],
        "image": item.get("image"),
        "active": bool(item["active"]),
    }


def deserialize_menu_item(raw):
    """Validate a parsed JSON dict and reconstruct a valid MenuItem object."""
    if not isinstance(raw, dict):
        raise ServiceError("Malformed menu record: expected a JSON object.", 400)
    item_id = raw.get("id")
    name = raw.get("name")
    category = raw.get("category")
    price_cents = raw.get("price_centavos")
    active = raw.get("active")
    image = raw.get("image")

    if not isinstance(item_id, str) or not item_id.strip():
        raise ServiceError("Malformed menu record: missing valid 'id'.", 400)
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 80:
        raise ServiceError("Malformed menu record: invalid 'name'.", 400)
    if category not in CATEGORIES:
        raise ServiceError(f"Malformed menu record: invalid category '{category}'.", 400)
    if not is_int(price_cents) or not 0 <= price_cents <= MAX_PRICE_CENTS:
        raise ServiceError("Malformed menu record: invalid 'price_centavos'.", 400)
    if not isinstance(active, bool):
        raise ServiceError("Malformed menu record: 'active' must be boolean.", 400)

    return MenuItem(
        id=item_id.strip(),
        name=name.strip(),
        category=category,
        price=(Decimal(price_cents) / Decimal("100")).quantize(Decimal("0.01")),
        image=image if isinstance(image, str) else None,
        active=active,
    )


def save_menu_backup(items, path=DEFAULT_BACKUP_PATH):
    """Serialize a list of MenuItem objects to a UTF-8 JSON file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [serialize_menu_item(item) for item in items]
    with open(path, mode="w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
    return len(payload)


def load_menu_backup(path=DEFAULT_BACKUP_PATH):
    """Read JSON from disk and reconstruct a list of validated MenuItem instances."""
    path = Path(path)
    try:
        with open(path, mode="r", encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError:
        raise ServiceError("Menu backup file not found.", 404)
    except json.JSONDecodeError as error:
        raise ServiceError(f"Corrupted JSON backup file: {error.msg}.", 400)

    if not isinstance(data, list):
        raise ServiceError("Malformed menu backup: expected a JSON array.", 400)
    return [deserialize_menu_item(entry) for entry in data]