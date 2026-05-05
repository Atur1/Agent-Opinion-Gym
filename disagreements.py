"""Agent factory.

The agents now have more clearly separated roles, while still supporting the
original idea of different prompts and temperatures.
"""

from __future__ import annotations

from agent import Agent
from setup import MODEL


def build_agents(model: str | None = None, use_cache: bool = True) -> list[Agent]:
    model = model or MODEL
    agent_specs = [
        {
            "role": "cautious_solver",
            "style": "You are cautious and avoid risky assumptions. Check the wording before answering.",
            "temperature": 0.2,
        },
        {
            "role": "direct_solver",
            "style": "You are direct and efficient. Give the most likely answer with brief reasoning.",
            "temperature": 0.4,
        },
        {
            "role": "skeptic",
            "style": "You are skeptical and actively look for traps, ambiguity, and misleading wording.",
            "temperature": 0.6,
        },
        {
            "role": "heuristic_solver",
            "style": "You prefer simple heuristics, but revise your answer if peer evidence is strong.",
            "temperature": 0.8,
        },
        {
            "role": "formal_verifier",
            "style": "You are analytical and methodical. Verify arithmetic and logical implications carefully.",
            "temperature": 1.0,
        },
    ]
    return [
        Agent(
            agent_id=i,
            style_prompt=spec["style"],
            temperature=spec["temperature"],
            role=spec["role"],
            model=model,
            use_cache=use_cache,
        )
        for i, spec in enumerate(agent_specs)
    ]
