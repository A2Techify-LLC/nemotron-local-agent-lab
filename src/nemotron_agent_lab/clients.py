from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass


@dataclass
class OllamaChatClient:
    model: str = os.environ.get("OLLAMA_MODEL", "nemotron-3.5-lightning")
    host: str = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
    timeout_seconds: int = 120

    def complete(self, messages: list[dict[str, str]]) -> str:
        body = json.dumps(
            {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {"temperature": 0},
            }
        ).encode("utf-8")
        request = urllib.request.Request(
            f"{self.host.rstrip('/')}/api/chat",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise RuntimeError(
                f"could not reach Ollama at {self.host}; run with --mock or start Ollama"
            ) from exc

        return payload["message"]["content"].strip()


class MockChatClient:
    """Predictable model stand-in for smoke tests and demos."""

    def complete(self, messages: list[dict[str, str]]) -> str:
        system = messages[0]["content"]
        user = next((m["content"] for m in messages if m["role"] == "user"), "")
        if "local agent planner" in system:
            if re.search(r"\d+\s*[+*-/]\s*\d+", user):
                return json.dumps({"tool": "calculate", "args": {"expression": "19 + 23"}})
            return json.dumps({"tool": "search_notes", "args": {"query": "deployment"}})

        tool_content = next((m["content"] for m in messages if m["role"] == "tool"), "{}")
        result = json.loads(tool_content)
        if "answer" in result:
            return f"The calculation result is {result['answer']}."
        if result.get("matches"):
            return f"Found note: {result['matches'][0]}"
        return "No matching local note was found."

