"""Command-line interface for Open Source Radar AI."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Iterable

from .config import load_config
from .fetch import fetch_trending_repositories
from .logging_utils import configure_logging, get_logger


LOGGER = get_logger(__name__)


def main_fetch(argv: Iterable[str] | None = None) -> int:
    """Entry point for the ``radar-fetch`` console script."""
    _ = list(argv or [])
    configure_logging()

    try:
        config = load_config()
        repositories = fetch_trending_repositories(config)
    except Exception as exc:  # noqa: BLE001
        LOGGER.exception("Fetch failed: %s", exc)
        return 1

    LOGGER.info("Fetched %d trending repositories successfully.", len(repositories))
    return 0


def main_run(argv: Iterable[str] | None = None) -> int:
    """Entry point for the ``radar-run`` console script."""
    _ = list(argv or [])
    configure_logging()

    try:
        from .pipeline import run_pipeline

        result = run_pipeline(load_config())
    except Exception as exc:  # noqa: BLE001
        LOGGER.exception("Pipeline run failed: %s", exc)
        return 1

    LOGGER.info("Pipeline complete: %s", result)
    return 0


def main_backfill(argv: Iterable[str] | None = None) -> int:
    """Entry point for the ``radar-backfill`` console script."""
    args = list(argv if argv is not None else sys.argv[1:])
    configure_logging()

    categorize = "--no-llm" not in args
    try:
        from .backfill import run_backfill

        docs_dir = Path(os.getenv("RADAR_DOCS_DIR", "docs"))
        count = run_backfill(docs_dir, categorize=categorize)
    except Exception as exc:  # noqa: BLE001
        LOGGER.exception("Backfill failed: %s", exc)
        return 1

    LOGGER.info("Backfill complete: %d pages added to catalog.", count)
    return 0


def main_character(argv: Iterable[str] | None = None) -> int:
    """Entry point for the ``radar-character`` console script."""
    args = list(argv if argv is not None else sys.argv[1:])
    configure_logging()

    if len(args) < 2:
        LOGGER.error(
            "Usage: radar-character <name> <role> [--docs-dir PATH] "
            "[--age AGE] [--gender GENDER] [--origin ORIGIN]"
        )
        return 2

    name, role = args[:2]
    if not name.strip() or not role.strip():
        LOGGER.error("Character name and role cannot be empty.")
        return 2
    optional_args = args[2:]
    options: dict[str, str] = {}
    docs_dir = Path(os.getenv("RADAR_DOCS_DIR", "docs"))

    index = 0
    while index < len(optional_args):
        option = optional_args[index]
        if option == "--docs-dir" and index + 1 < len(optional_args):
            docs_dir = Path(optional_args[index + 1])
            index += 2
            continue
        if option in {"--age", "--gender", "--origin"} and index + 1 < len(optional_args):
            options[option] = optional_args[index + 1]
            index += 2
            continue
        LOGGER.error("Unknown or incomplete character option: %s", option)
        return 2

    from .characters import character_markdown_path, write_character_profile
    from .models import CharacterProfile

    age_text = options.get("--age")
    try:
        age = int(age_text) if age_text is not None else None
    except ValueError:
        LOGGER.error("--age must be an integer.")
        return 2

    character = CharacterProfile(
        name=name,
        role=role,
        age=age,
        gender=options.get("--gender"),
        origin=options.get("--origin"),
    )

    try:
        changed = write_character_profile(character, docs_dir=docs_dir)
    except Exception as exc:  # noqa: BLE001
        LOGGER.exception("Character generation failed: %s", exc)
        return 1

    LOGGER.info(
        "Character profile %s: %s",
        "updated" if changed else "unchanged",
        character_markdown_path(character, docs_dir=docs_dir),
    )
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main_fetch())

