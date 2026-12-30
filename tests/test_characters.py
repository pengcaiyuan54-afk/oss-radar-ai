"""Tests for character profile Markdown generation."""

from pathlib import Path

from open_source_radar_ai.characters import (
    character_markdown_path,
    character_slug,
    render_character_profile,
    write_character_profile,
)
from open_source_radar_ai.models import CharacterProfile


def make_character() -> CharacterProfile:
    return CharacterProfile(
        name="Lin Zhao",
        role="Open source maintainer",
        age=32,
        gender="Non-binary",
        origin="Harbor District",
        appearance="Short dark hair, calm gray eyes, blue engineering jacket.",
        personality=("Observant", "Pragmatic"),
        goals=("Make contributor onboarding easy.",),
        strengths=("System design", "Clear communication"),
        weaknesses=("Overcommits during release cycles."),
        skills=("Python", "Architecture review"),
        relationships=("Mentor to Mina.", "Former teammate of Arin."),
        backstory="Lin grew up repairing community networks.",
        motivation="Turn complex systems into shared infrastructure.",
        inner_conflict="Lin wants control while the community needs autonomy.",
        quote="Good tools make room for people.",
        tags=("developer", "mentor"),
    )


def test_render_complete_character_profile():
    text = render_character_profile(make_character())

    assert 'title: "Lin Zhao"' in text
    assert "- **Role**: Open source maintainer" in text
    assert "## Personality" in text
    assert "- Observant" in text
    assert "## Backstory" in text
    assert "> Good tools make room for people." in text


def test_character_validation():
    try:
        render_character_profile(CharacterProfile(name="", role="Hero"))
    except ValueError as exc:
        assert "name" in str(exc)
    else:
        raise AssertionError("Expected empty name to fail.")


def test_character_slugs_are_collision_resistant():
    assert character_slug("Lin Zhao") != character_slug("Lin/Zhao")
    assert character_slug("林昭") != character_slug("林昭二")


def test_character_name_is_yaml_safe():
    character = CharacterProfile(name='Lin: "Zhao"', role="Hero")
    text = render_character_profile(character)
    assert 'title: "Lin: \\"Zhao\\""' in text


def test_write_character_profile_is_deterministic(tmp_path: Path):
    changed = write_character_profile(make_character(), docs_dir=tmp_path)
    path = character_markdown_path(make_character(), docs_dir=tmp_path)

    assert changed is True
    assert path.exists()
    assert write_character_profile(make_character(), docs_dir=tmp_path) is False
