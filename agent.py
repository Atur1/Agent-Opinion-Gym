"""Agent implementation with retries, per-agent model support, and graded peer scoring."""

from __future__ import annotations

import hashlib
import json
import logging
import time
from typing import Any

from evaluation import answer_format_instruction, safe_json_parse
from setup import MODEL, client

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

_RESPONSE_CACHE: dict[str, str] = {}


class Agent:
    def __init__(
        self,
        agent_id: int,
        style_prompt: str,
        temperature: float = 0.7,
        role: str = "solver",
        model: str | None = None,
        max_retries: int = 3,
        use_cache: bool = True,
    ):
        self.id = agent_id
        self.style_prompt = style_prompt
        self.temperature = temperature
        self.role = role
        self.model = model or MODEL
        self.max_retries = max_retries
        self.use_cache = use_cache
        self.last_answer: str | None = None
        self.last_reasoning: str | None = None
        self.last_usage: dict[str, Any] = {}

    def _cache_key(self, messages: list[dict[str, str]]) -> str:
        payload = json.dumps(
            {
                "model": self.model,
                "temperature": self.temperature,
                "messages": messages,
            },
            sort_keys=True,
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def call_llm(self, messages: list[dict[str, str]]) -> str:
        key = self._cache_key(messages)
        if self.use_cache and key in _RESPONSE_CACHE:
            logger.info("Agent %s using cached LLM response", self.id)
            return _RESPONSE_CACHE[key]

        delay = 1.0
        last_error: Exception | None = None
        for attempt in range(1, self.max_retries + 1):
            try:
                logger.info(
                    "Agent %s sending LLM request (model=%s, temp=%s, attempt=%s)",
                    self.id,
                    self.model,
                    self.temperature,
                    attempt,
                )
                response = client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=self.temperature,
                )
                self.last_usage = getattr(response, "usage", {}) or {}
                output = response.choices[0].message.content or ""
                if self.use_cache:
                    _RESPONSE_CACHE[key] = output
                return output
            except Exception as exc:  # API libraries differ, so keep this broad but bounded.
                last_error = exc
                logger.warning("Agent %s LLM request failed: %s", self.id, exc)
                if attempt < self.max_retries:
                    time.sleep(delay)
                    delay *= 2
        raise RuntimeError(f"Agent {self.id} failed after {self.max_retries} attempts") from last_error

    def solve(self, puzzle: dict[str, Any], peer_context: list[dict[str, Any]] | None = None) -> dict[str, Any]:
        context_block = ""
        if peer_context:
            context_block = "\n\nOther agents said:\n"
            for p in peer_context:
                context_block += f"Agent {p['agent_id']}: {p['answer']} | {p.get('reasoning', '')}\n"

        prompt = f"""
{self.style_prompt}

Agent role: {self.role}

Solve the puzzle:

{puzzle['question']}

{answer_format_instruction(puzzle)}
{context_block}
Return ONLY JSON:
{{
    "answer": "...",
    "reasoning": "2-3 concise sentences"
}}
"""

        output = self.call_llm(
            [
                {"role": "system", "content": "You are a reasoning agent in a controlled multi-agent experiment."},
                {"role": "user", "content": prompt},
            ]
        )

        parsed = safe_json_parse(output)
        if not parsed:
            parsed = {"answer": "ERROR", "reasoning": output}

        self.last_answer = str(parsed.get("answer", "ERROR"))
        self.last_reasoning = str(parsed.get("reasoning", ""))

        return {
            "agent_id": self.id,
            "answer": self.last_answer,
            "reasoning": self.last_reasoning,
            "model": self.model,
            "temperature": self.temperature,
            "role": self.role,
        }

    def evaluate_peers(self, peer_outputs: list[dict[str, Any]], puzzle: dict[str, Any]) -> dict[int, dict[str, Any]]:
        opinions: dict[int, dict[str, Any]] = {}
        for peer in peer_outputs:
            eval_prompt = f"""
Puzzle:
{puzzle['question']}

Expected answer format:
{answer_format_instruction(puzzle)}

Your answer: {self.last_answer}
Your reasoning: {self.last_reasoning}

Peer answer: {peer['answer']}
Peer reasoning: {peer.get('reasoning', '')}

Evaluate whether the peer is likely correct. Use a graded score, not only 0 or 1.

Return ONLY JSON:
{{
  "score": 0.0,
  "confidence": 0.0,
  "reason": "short justification"
}}
"""

            output = self.call_llm(
                [
                    {"role": "system", "content": "You are a critical evaluator of reasoning quality."},
                    {"role": "user", "content": eval_prompt},
                ]
            )

            parsed = safe_json_parse(output) or {}
            try:
                score = float(parsed.get("score", 0.0))
            except (TypeError, ValueError):
                score = 0.0
            try:
                confidence = float(parsed.get("confidence", 0.5))
            except (TypeError, ValueError):
                confidence = 0.5

            opinions[int(peer["agent_id"])] = {
                "score": max(0.0, min(1.0, score)),
                "confidence": max(0.0, min(1.0, confidence)),
                "reason": str(parsed.get("reason", "")),
            }
        return opinions