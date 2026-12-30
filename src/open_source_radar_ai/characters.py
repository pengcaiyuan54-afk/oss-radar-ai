"""Markdown generation for complete character profiles."""

from __future__ import annotations

import re
import hashlib
import json
from pathlib import Path

from .io_utils import atomic_write_text_if_changed, ensure_dir
from .models import CharacterProfile


def character_slug(name: str) -> str:
    """Return a collision-resistant ASCII-safe filename slug for a character name."""
    normalized = name.strip()
    slug = name.lower().strip()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    slug = re.sub(r"-{2,}", "-", slug).strip("-")
    if not slug:
        slug = "character"
    digest = hashlib.sha1(normalized.encode("utf-8")).hexdigest()[:8]
    return f"{slug}-{digest}"


def character_markdown_path(character: CharacterProfile, *, docs_dir: Path) -> Path:
    """Return the deterministic path for a character Markdown page."""
    return docs_dir / "characters" / f"{character_slug(character.name)}.md"


def _detail_line(label: str, value: str) -> str:
    return f"- **{label}**: {value}" if value else ""


def _list_section(title: str, items: tuple[str, ...]) -> list[str]:
    if not items:
        return []
    lines = ["", f"## {title}", ""]
    lines.extend(f"- {item}" for item in items)
    return lines


def render_character_profile(character: CharacterProfile) -> str:
    """Render a complete character profile as Markdown."""
    if not character.name.strip():
        raise ValueError("Character name cannot be empty.")
    if not character.role.strip():
        raise ValueError("Character role cannot be empty.")

    age = str(character.age) if character.age is not None else ""
    details = [
        _detail_line("Name", character.name),
        _detail_line("Role", character.role),
        _detail_line("Age", age),
        _detail_line("Gender", character.gender or ""),
        _detail_line("Origin", character.origin or ""),
        _detail_line("Tags", ", ".join(character.tags) if character.tags else ""),
    ]
    details = [line for line in details if line]

    lines = [
        "---",
        f"title: {json.dumps(character.name, ensure_ascii=False)}",
        "type: character",
        "---",
        "",
        f"# {character.name}",
        "",
        "## Profile",
        "",
        *details,
        "",
    ]

    if character.quote:
        lines.extend([f"> {character.quote}", ""])
    if character.appearance:
        lines.extend(["## Appearance", "", character.appearance, ""])

    lines.extend(_list_section("Personality", character.personality))
    lines.extend(_list_section("Goals", character.goals))
    lines.extend(_list_section("Strengths", character.strengths))
    lines.extend(_list_section("Weaknesses", character.weaknesses))
    lines.extend(_list_section("Skills", character.skills))
    lines.extend(_list_section("Relationships", character.relationships))

    narrative = (
        ("## Backstory", character.backstory),
        ("## Motivation", character.motivation),
        ("## Inner Conflict", character.inner_conflict),
    )
    for title, text in narrative:
        if text:
            lines.extend(["", title, "", text])

    lines.extend([""])
    return "\n".join(lines)


def write_character_profile(
    character: CharacterProfile,
    *,
    docs_dir: Path,
) -> bool:
    """Write a character profile deterministically."""
    path = character_markdown_path(character, docs_dir=docs_dir)
    ensure_dir(path.parent)
    content = render_character_profile(character)
    return atomic_write_text_if_changed(path, content)


__all__ = [
    "character_slug",
    "character_markdown_path",
    "render_character_profile",
    "write_character_profile",
]
