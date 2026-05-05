from agent import Agent


def build_agents():
    styles = [
        "You are cautious and avoid risky assumptions. Answer clearly and briefly.",
        "You are bold and rely on intuition. Answer directly.",
        "You are skeptical and question patterns. Answer in a concise way.",
        "You prefer simple heuristics over deep reasoning. Keep reasoning short.",
        "You are analytical and methodical. Be precise and short."
    ]

    return [Agent(i, styles[i]) for i in range(5)]
