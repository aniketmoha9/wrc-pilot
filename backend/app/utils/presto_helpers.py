import uuid
import json
from datetime import datetime
from typing import Optional, Any, Dict, List
from app.models import User


def row_to_user(row: Optional[dict]) -> Optional[User]:
    """Helper function to map a row to a User DTO"""
    if not row:
        return None
    _id = row["id"]
    if not isinstance(_id, uuid.UUID):
        _id = uuid.UUID(str(_id))
    return User(
        id=_id,
        email=row["email"],
        hashed_password=row["hashed_password"],
        is_active=bool(row["is_active"]),
        is_superuser=bool(row["is_superuser"]),
        full_name=row.get("full_name"),
    )


def to_dt(x: Any) -> datetime:
    if isinstance(x, datetime):
        return x
    return datetime.fromisoformat(str(x))


def fmt_ts(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def normalize_map(value: Any) -> Dict[str, str]:
    if value is None:
        return {}
    if isinstance(value, dict):
        return {str(k): str(v) for k, v in value.items()}
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            if isinstance(parsed, dict):
                return {str(k): str(v) for k, v in parsed.items()}
        except Exception:
            return {}
    return {}


def normalize_track_data(track_data: str) -> dict:
    """
    Convert track_data keys 'x' and 'y' from JSON strings to dicts.
    """
    if not track_data:
        return {}
    track_data = json.loads(track_data)
    normalized = {}
    for k, v in track_data.items():
        if isinstance(v, str):
            try:
                normalized[k] = json.loads(v)
            except json.JSONDecodeError:
                normalized[k] = v  # fallback to original string
        else:
            normalized[k] = v
    return normalized


def normalize_array(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(x) for x in value]
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            if isinstance(parsed, list):
                return [str(x) for x in parsed]
        except json.JSONDecodeError:
            return [value] 
    return []


def normalize_array_of_maps(value: Any) -> List[Dict[str, str]]:
    """
    Normalize ARRAY(MAP(VARCHAR, VARCHAR)) stored as JSON strings into List[Dict[str, str]]. Handles both Python lists and double-encoded JSON strings.
    """
    if value is None:
        return []
    # If already a Python list of dicts
    if isinstance(value, list):
        out = []
        for item in value:
            if isinstance(item, dict):
                out.append({str(k): str(v) for k, v in item.items()})
            elif isinstance(item, str):  # try decoding string dicts
                try:
                    parsed = json.loads(item)
                    if isinstance(parsed, dict):
                        out.append({str(k): str(v) for k, v in parsed.items()})
                except json.JSONDecodeError:
                    continue
        return out
    # If it's a JSON string
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            if isinstance(parsed, list):
                return normalize_array_of_maps(parsed)
        except json.JSONDecodeError:
            return []

    return []


def process_driving_styles(driving_styles: Dict[str, str]) -> Dict[str, Any]:
    """Process driving styles and convert JSON strings to proper objects"""
    processed = {}
    for key, value in driving_styles.items():
        if key == "time_in_gear" and isinstance(value, str):
            try:
                processed[key] = json.loads(value)
            except (json.JSONDecodeError, TypeError):
                processed[key] = value
        else:
            processed[key] = value
    return processed


def process_highlight_styles(driving_styles: Dict[str, str]) -> Dict[str, Any]:
    """Process driving styles and convert JSON strings to proper objects"""
    processed = {}
    for key, value in driving_styles.items():
        if (key == "highlight_images_urls" or key == "highlight_images_captions") and isinstance(value, str):
            try:
                processed[key] = json.loads(value)
            except (json.JSONDecodeError, TypeError):
                processed[key] = value
        else:
            processed[key] = value
    return processed