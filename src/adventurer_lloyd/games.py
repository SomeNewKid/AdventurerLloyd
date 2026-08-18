from __future__ import annotations

import random

from opentelemetry import trace

_TRACER = trace.get_tracer(__name__)


def get_text_adventure_game() -> str:
    """Return a random text adventure game."""
    games = [
        "The Hitchhiker's Guide to the Galaxy",
        "Colossal Cave Adventure",
        "Trinity",
        "The Lurking Horror",
        "Adventureland",
    ]
    game = _choose_game("adventurer_lloyd.choose_text_adventure_game", games)
    print(f"get_text_adventure_game() returning: {game}")
    return game


def get_graphical_adventure_game() -> str:
    """Return a random graphical adventure game."""
    games = [
        "The Secret of Monkey Island",
        "Day of the Tentacle",
        "Grim Fandango",
        "The Longest Journey",
        "Space Quest",
    ]
    game = _choose_game("adventurer_lloyd.choose_graphical_adventure_game", games)
    print(f"get_graphical_adventure_game() returning: {game}")
    return game


def _choose_game(span_name: str, games: list[str]) -> str:
    with _TRACER.start_as_current_span(span_name) as span:
        game = random.choice(games)
        span.set_attribute("adventurer_lloyd.candidate_count", len(games))
        span.set_attribute("adventurer_lloyd.selected_game", game)
        return game
