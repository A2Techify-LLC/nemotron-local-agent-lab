"""Local-first agent sample for Ollama models."""

__all__ = ["Agent", "MockChatClient", "OllamaChatClient"]

from .agent import Agent
from .clients import MockChatClient, OllamaChatClient

