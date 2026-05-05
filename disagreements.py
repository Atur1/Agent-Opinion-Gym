from agent import Agent


def build_agents():
    styles = [
        "You are cautious and avoid risky assumptions. Answer clearly and briefly.",
        "You are bold and rely on intuition. Answer directly.",
        "You are skeptical and question patterns. Answer in a concise way.",
        "You prefer simple heuristics over deep reasoning. Keep reasoning short.",
        "You are analytical and methodical. Be precise and short."
    ]
    temperatures = [0.2, 0.4, 0.6, 0.8, 1.0]

    return [Agent(i, styles[i], temperatures[i]) for i in range(5)]
