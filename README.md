# Adventurer Lloyd

Adventurer Lloyd is a small Python command-line sample for exploring
observability with the LlamaIndex framework. It sends LlamaIndex agent traces
and custom application spans to a local Phoenix dashboard.

> [!WARNING]
> This is an experimental project and should not be considered production-ready.

The adventure-game recommendation domain is intentionally small. The point of
the project is to make tracing behavior visible: LLM calls, tool calls, and
custom spans from ordinary Python code can all be inspected in Phoenix.

## What It Does

The CLI accepts a prompt such as:

```powershell
.\.venv\Scripts\python.exe -m adventurer_lloyd "An adventure game like Zork."
```

The agent then:

- initializes OpenTelemetry tracing for Phoenix
- sends traces to a local Phoenix collector
- sends the user's prompt to a Claude-backed LlamaIndex `FunctionAgent`
- calls exactly one recommendation tool
- records a custom span inside the tool implementation
- annotates that custom span with the number of candidates considered and the
  selected game
- flushes traces before the short-lived CLI process exits

The final recommendation is secondary. It exists to provide a tiny, predictable
agent workflow that is easy to inspect in an observability tool.

## Requirements

- Python 3.11.
- PowerShell on Windows.
- Docker Desktop for the local Phoenix dashboard.
- An `ANTHROPIC_API_KEY` environment variable for Claude model calls.

## Setup

Create the virtual environment and install the project with development
dependencies:

```powershell
.\scripts\setup-dev.ps1
```

The setup script expects Python 3.11 at the path configured in
`scripts\setup-dev.ps1`.

## Phoenix Dashboard

Start Phoenix in Docker before running the agent:

```powershell
docker run -p 6006:6006 -p 4317:4317 -i -t arizephoenix/phoenix:latest
```

Open the dashboard at:

```text
http://localhost:6006
```

The application sends OTLP traces to the Phoenix gRPC collector at:

```text
localhost:4317
```

Traces are grouped under the Phoenix project name `adventurer-lloyd`.

## Running

With Phoenix running, run the agent from the repository root:

```powershell
.\.venv\Scripts\python.exe -m adventurer_lloyd "An adventure game like Zork."
```

After the command finishes, refresh Phoenix and inspect the trace. The trace
should include LlamaIndex spans for the agent and tool call, plus one custom
application span:

- `adventurer_lloyd.choose_text_adventure_game`
- `adventurer_lloyd.choose_graphical_adventure_game`

The custom span includes:

- `adventurer_lloyd.candidate_count`
- `adventurer_lloyd.selected_game`

## Development Checks

Run formatting, linting, type checking, and tests:

```powershell
.\scripts\check.ps1
```

This runs:

- `ruff format .`
- `ruff check .`
- `pyright`
- `pytest`

## Project Structure

```text
src/adventurer_lloyd/
  __main__.py  Package entry point for python -m adventurer_lloyd
  cli.py       Command-line entry point
  agent.py     LlamaIndex agent setup and Phoenix tracing configuration
  games.py     Recommendation tools and custom application spans

tests/
  test_smoke.py

scripts/
  setup-dev.ps1
  check.ps1
```

## Notes

This project is an observability learning exercise, not a real game
recommendation system. The candidate game lists are hardcoded and the selected
game is random.

The app uses OpenTelemetry directly to export traces to Phoenix. It avoids
importing Phoenix server code in the CLI process; Phoenix runs separately in
Docker as the dashboard and collector.

Agent behavior and final wording can vary between runs because tool selection
and final response generation are model-driven. Anthropic API calls may incur
usage costs.

## Third-Party Notices

This project has direct runtime dependencies on third-party Python packages,
including `llama-index-core`, `llama-index-llms-anthropic`, `arize-phoenix`, and
`openinference-instrumentation-llama-index`. See each package's PyPI license
metadata for full license and notice terms.

## License

GNU General Public License v3.0. See the `LICENSE` file for details.
