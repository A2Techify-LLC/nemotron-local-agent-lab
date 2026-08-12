from __future__ import annotations

import argparse

from .agent import Agent
from .clients import MockChatClient, OllamaChatClient


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a tiny local Ollama agent loop.")
    parser.add_argument("request", help="Task for the agent")
    parser.add_argument("--mock", action="store_true", help="Use deterministic mock mode")
    args = parser.parse_args()

    client = MockChatClient() if args.mock else OllamaChatClient()
    print(Agent.with_defaults(client).run(args.request))


if __name__ == "__main__":
    main()

