from typing import Optional


def strip_title(v: str) -> str:
    """Trim whitespace and reject titles that are blank once trimmed."""
    cleaned = v.strip()
    if not cleaned:
        raise ValueError("Title cannot be blank")
    return cleaned


def strip_optional_title(v: Optional[str]) -> Optional[str]:
    """Same as strip_title, but passes through None for optional/partial-update fields."""
    if v is None:
        return v
    return strip_title(v)
