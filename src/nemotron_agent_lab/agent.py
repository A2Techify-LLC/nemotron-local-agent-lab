from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Protocol

from .tools import ToolRegistry, default_registry


class ChatClient(Protocol):
    def complete(self, messages: list[dict[str, str]]) -> str:
        """Return assistant text for chat-style messages."""


PLAN_PROMPT = """You are a local agent planner.
Return exactly one JSON object with this schema:
{"tool":"search_notes|calculate","args":{...}}

Use search_notes when the user asks about local notes.
Use calculate when arithmetic is requested.
Do not include markdown.
"""


FINAL_PROMPT = """You are a local agent summarizer.
Answer the user with the tool result. Be concise and mention any uncertainty.
"""


@dataclass
class Agent:
    chat_client: ChatClient
    tools: ToolRegistry

    @classmethod
    def with_defaults(cls, chat_client: ChatClient) -> "Agent":
        return cls(chat_client=chat_client, tools=default_registry())

    def run(self, user_request: str) -> str:
        plan_text = self.chat_client.complete(
            [
                {"role": "system", "content": PLAN_PROMPT},
                {"role": "user", "content": user_request},
            ]
        )
        plan = self._parse_plan(plan_text)
        tool_result = self.tools.run(plan["tool"], plan.get("args", {}))
        return self.chat_client.complete(
            [
                {"role": "system", "content": FINAL_PROMPT},
                {"role": "user", "content": user_request},
                {"role": "tool", "content": json.dumps(tool_result, sort_keys=True)},
            ]
        )

    @staticmethod
    def _parse_plan(plan_text: str) -> dict[str, object]:
        try:
            plan = json.loads(plan_text)
        except json.JSONDecodeError as exc:
            raise ValueError(f"model returned invalid JSON: {plan_text}") from exc

        if not isinstance(plan, dict) or "tool" not in plan:
            raise ValueError(f"model returned an invalid plan: {plan_text}")
        if not isinstance(plan.get("args", {}), dict):
            raise ValueError(f"model returned invalid tool args: {plan_text}")
        return plan

