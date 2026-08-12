# Nemotron Local Agent Lab

A small local-first agent scaffold for trying agent loops with Ollama models such
as `nemotron-3.5-lightning`.

The sample keeps the moving parts intentionally small:

- a chat adapter for Ollama's local HTTP API
- a deterministic mock adapter for tests and machines without a large model
- two safe local tools: note search and arithmetic
- a tiny agent loop that plans, calls one tool, and summarizes the result

## Requirements

- Python 3.10+
- Optional: Ollama, if you want to run against a real local model

No paid API, cloud account, or secret is required.

## Quick Start

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Run in mock mode:

```bash
nemotron-agent --mock "Find the deployment note and add 19 + 23"
```

Run with Ollama:

```bash
ollama pull nemotron-3.5-lightning
nemotron-agent "Find the deployment note and add 19 + 23"
```

Use a smaller model for quick local testing:

```bash
OLLAMA_MODEL=qwen3:4b nemotron-agent "Summarize the release note"
```

## How It Works

The agent asks the model for a single JSON action:

```json
{"tool": "search_notes", "args": {"query": "deployment"}}
```

It executes the safe local tool, then asks the model to produce a final answer
from the tool output. The prompt is deliberately constrained so you can inspect
and adapt it without pulling in a framework.

## Notes

`nemotron-3.5-lightning` is a large model. Ollama's launch post describes it as
a 30B total parameter model with 3B active parameters per token and up to 1M
token context. That makes it interesting for long-running local agents, but you
should still choose a model size that fits your hardware.

