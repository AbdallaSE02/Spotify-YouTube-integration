"""Utility helpers for filename sanitization and formatting."""

import re


def sanitize_filename(name: str) -> str:
    """Remove or replace characters that are invalid in filenames."""
    # Replace path separators and other problematic chars
    name = re.sub(r'[<>:"/\\|?*]', "", name)
    # Collapse multiple spaces/dots
    name = re.sub(r"\s+", " ", name).strip()
    name = name.strip(".")
    # Limit length (keep room for track number prefix and .mp3 extension)
    if len(name) > 200:
        name = name[:200]
    return name


def format_duration(ms: int) -> str:
    """Format milliseconds to mm:ss display string."""
    total_seconds = ms // 1000
    minutes = total_seconds // 60
    seconds = total_seconds % 60
    return f"{minutes}:{seconds:02d}"
