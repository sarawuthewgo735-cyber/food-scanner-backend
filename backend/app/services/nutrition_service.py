from app.models.nutrition import FIELDS

MULTIPLIERS = {"small": 0.75, "normal": 1.00, "large": 1.35}


def values(source) -> dict:
    return {name: getattr(source, name, None) for name in FIELDS}


def scale(original: dict, multiplier: float) -> dict:
    return {k: None if v is None else round(v * multiplier, 2) for k, v in original.items()}


def status(original: dict) -> str:
    return "missing" if any(v is None for v in original.values()) else "available"
