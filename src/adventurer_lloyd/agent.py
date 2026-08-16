"""LlamaIndex integration for Adventurer Lloyd."""

from __future__ import annotations

import asyncio

from llama_index.core.agent.workflow import FunctionAgent
from llama_index.core.tools import FunctionTool
from llama_index.llms.anthropic import Anthropic

from .games import get_graphical_adventure_game, get_text_adventure_game

_MODEL_NAME = "claude-opus-5"

_INSTRUCTIONS = """
You recommend PC computer adventure games.

The user will ask for a recommendation, often by naming an adventure game they
already know or have already played.

You must call exactly one available recommendation tool before answering:

- Call recommend_text_adventure_game when the user is asking for something like
  a parser-based or text adventure game.
- Call recommend_graphical_adventure_game when the user is asking for something
  like a graphical or point-and-click adventure game.

Never call both tools. Do not answer without using a tool. Recommend the game
returned by the tool, and keep the final answer to one short sentence.
""".strip()


def recommend_text_adventure_game() -> str:
    """Return the name of a text adventure game the user has not already played."""
    return get_text_adventure_game()


def recommend_graphical_adventure_game() -> str:
    """Return the name of a graphical adventure game the user has not already played."""
    return get_graphical_adventure_game()


def get_agent_response(prompt: str) -> str:
    """Return the agent's final response to the user's adventure-game request."""
    return asyncio.run(_get_agent_response(prompt))


async def _get_agent_response(prompt: str) -> str:
    text_tool = FunctionTool.from_defaults(fn=recommend_text_adventure_game)
    graphical_tool = FunctionTool.from_defaults(fn=recommend_graphical_adventure_game)
    agent = FunctionAgent(
        name="Adventurer Lloyd",
        system_prompt=_INSTRUCTIONS,
        llm=Anthropic(
            model=_MODEL_NAME,
            max_tokens=256,
            timeout=None,
        ),
        tools=[
            text_tool,
            graphical_tool,
        ],
        allow_parallel_tool_calls=False,
    )
    result = await agent.run(prompt)

    return str(result)
