"""Skill management service."""

import uuid
from pathlib import Path

from ..config import settings


def generate_skill_filename(original_name: str) -> str:
    """Generate a unique filename for uploaded skill ZIP."""
    ext = Path(original_name).suffix or ".zip"
    return f"{uuid.uuid4().hex}{ext}"


def save_skill_file(content: bytes, filename: str) -> Path:
    """Save uploaded skill ZIP to disk. Returns the saved file path."""
    dest = settings.skills_dir / filename
    dest.write_bytes(content)
    return dest


def delete_skill_file(file_path: str) -> None:
    """Delete a skill ZIP file from disk."""
    p = Path(file_path)
    if p.exists():
        p.unlink()
