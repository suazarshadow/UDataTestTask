import json
import re
from typing import Any, Optional



def to_int(value: Any) -> Optional[int]:
    if value is None:
        return None

    digits = re.sub(r"[^\d]", "", str(value)) 
    return int(digits) if digits else None

def get_nested(data: dict, *keys, default=None):
    current = data
    for key in keys:
        if not isinstance(current, dict):
            return default
        current = current.get(key)
        if current is None:
            return default
    return current


def extract_uvl_ad(html: str) -> Optional[dict]:
    match = re.search(r'UVL\.AD\s*=\s*({.*?});\s*UVL\.', html, re.DOTALL)
    if not match:
        match = re.search(r'UVL\.AD\s*=\s*({.*?});', html, re.DOTALL)

    if not match:
        return None

    raw_json = match.group(1)

    try:
        return json.loads(raw_json)
    except json.JSONDecodeError:
        return None


def fmt_mileage(value: Any) -> Optional[str]:
    num = to_int(value)
    return num if num is not None else None


def fmt_engine(ad_data: dict) -> Optional[int]:
    cc = to_int(get_nested(ad_data, "engine", "size", "cc"))
    if cc:
        return cc

    litres = get_nested(ad_data, "engine", "size", "litres")
    if litres:
        return to_int(litres * 1000) if isinstance(litres, (int, float)) else to_int(litres)

    return None


def fmt_range(ad_data: dict) -> Optional[int]:
    battery_range = to_int(get_nested(ad_data, "battery", "range", "value"))
    if battery_range is not None:
        return battery_range

    total_range = to_int(get_nested(ad_data, "consumption", "range", "values", "total"))
    if total_range is not None:
        return total_range

    return None


def map_ad_to_item(ad: dict, url: str | None = None) -> dict:
    name = get_nested(ad, "title")
    model = get_nested(ad, "specification", "derivative")


    return {
        "name": name or get_nested(ad, "sale_title"),
        "model": model or get_nested(ad, "sale_title"),
        "mileage": fmt_mileage(get_nested(ad, "condition_and_state", "mileage")),
        "registered": get_nested(ad, "dates", "registration"),
        "engine": fmt_engine(ad),
        "range": fmt_range(ad),
        "exterior": get_nested(ad, "colour", "manufacturer_colour"),
        "fuel": get_nested(ad, "engine", "fuel") or get_nested(ad, "specification", "raw_fuel_type"),
        "transmission": get_nested(ad, "specification", "transmission"),
        "registration": get_nested(ad, "identification", "registration"),
        "upholstery": get_nested(ad, "specification", "interior"),
    }