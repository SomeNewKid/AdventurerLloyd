"""LlamaIndex integration for Adventurer Lloyd."""

from __future__ import annotations

import asyncio
import os
from pathlib import Path
from typing import Any

from llama_index.core.agent.workflow import FunctionAgent
from llama_index.core.tools import FunctionTool
from llama_index.llms.anthropic import Anthropic

from .games import get_graphical_adventure_game, get_text_adventure_game

_MODEL_NAME = "claude-opus-5"
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_PHOENIX_COLLECTOR_ENDPOINT = "localhost:4317"
_PHOENIX_PROJECT_NAME = "adventurer-lloyd"
_PHOENIX_WORKING_DIR = _PROJECT_ROOT / ".phoenix"
_TRACING_ENABLED = False
_TRACER_PROVIDER: Any | None = None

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
    _enable_tracing()
    response = asyncio.run(_get_agent_response(prompt))
    _flush_traces()
    return response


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


def _enable_tracing() -> None:
    global _TRACER_PROVIDER, _TRACING_ENABLED

    if _TRACING_ENABLED:
        return

    os.environ.setdefault("PHOENIX_WORKING_DIR", str(_PHOENIX_WORKING_DIR))

    from openinference.instrumentation.llama_index import LlamaIndexInstrumentor
    from openinference.semconv.resource import ResourceAttributes
    from opentelemetry import trace
    from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor

    endpoint = os.getenv("PHOENIX_COLLECTOR_ENDPOINT", _PHOENIX_COLLECTOR_ENDPOINT)
    project_name = os.getenv("PHOENIX_PROJECT_NAME", _PHOENIX_PROJECT_NAME)
    resource = Resource(
        attributes={
            ResourceAttributes.PROJECT_NAME: project_name,
            "service.name": project_name,
        },
    )
    tracer_provider = TracerProvider(resource=resource)
    span_exporter = OTLPSpanExporter(endpoint=endpoint, insecure=True)
    span_processor = BatchSpanProcessor(span_exporter)
    tracer_provider.add_span_processor(span_processor)
    trace.set_tracer_provider(tracer_provider)

    LlamaIndexInstrumentor().instrument(tracer_provider=tracer_provider)
    _TRACER_PROVIDER = tracer_provider
    _TRACING_ENABLED = True


def _flush_traces() -> None:
    if _TRACER_PROVIDER is not None:
        _TRACER_PROVIDER.force_flush()
