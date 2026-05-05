import json
import logging
from setup import client, MODEL
from evaluation import safe_json_parse

logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

class Agent:
    def __init__(self, agent_id, style_prompt, temperature=0.7):
        self.id = agent_id
        self.style_prompt = style_prompt
        self.temperature = temperature
        self.last_answer = None
        self.last_reasoning = None

    def call_llm(self, messages):
        logger.info(f"Agent {self.id} sending LLM request ({len(messages)} messages, temp={self.temperature})")
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=self.temperature,
        )
        logger.info(f"Agent {self.id} received LLM response")
        return response.choices[0].message.content

    def solve(self, puzzle, peer_context=None):
        context_block = ""

        if peer_context:
            context_block = "\n\nOther agents said:\n"
            for p in peer_context:
                context_block += f"Agent {p['agent_id']}: {p['answer']} | {p['reasoning']}\n"

        prompt = f"""
{self.style_prompt}

Solve the puzzle:

{puzzle['question']}

{context_block}
Return JSON:
{{
    "answer": "...",
    "reasoning": "2-3 sentences"
}}
"""

        output = self.call_llm([
            {"role": "system", "content": "You are a reasoning agent."},
            {"role": "user", "content": prompt}
        ])

        parsed = safe_json_parse(output)
        if not parsed:
            parsed = {"answer": "ERROR", "reasoning": output}

        self.last_answer = parsed.get("answer", "ERROR")
        self.last_reasoning = parsed.get("reasoning", "")

        return {
            "agent_id": self.id,
            "answer": self.last_answer,
            "reasoning": self.last_reasoning
        }

    def evaluate_peers(self, peer_outputs, puzzle):
        opinions = {}

        for peer in peer_outputs:
            eval_prompt = f"""
Puzzle:
{puzzle['question']}

Your answer: {self.last_answer}
Your reasoning: {self.last_reasoning}

Peer answer: {peer['answer']}
Peer reasoning: {peer['reasoning']}

Is the peer likely correct?

Return ONLY JSON:
{{ "score": 0 or 1 }}
"""

            output = self.call_llm([
                {"role": "system", "content": "You are a critical evaluator."},
                {"role": "user", "content": eval_prompt}
            ])

            parsed = safe_json_parse(output)
            score = 0
            if parsed is not None:
                try:
                    score = int(parsed.get("score", 0))
                except (TypeError, ValueError):
                    score = 0
            opinions[peer["agent_id"]] = max(0, min(1, score))

        return opinions
