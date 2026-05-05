# Agent-Opinion-Gym Improved

This version modifies the MVP code for the dissertation evaluation. It keeps the original three-round multi-agent experiment, but adds safer pruning, graded trust, better answer checking, richer CSV logs, and basic tests.

## Main changes

- Task-aware answer checking instead of strict string equality.
- Graded peer evaluation: agents return `score`, `confidence`, and `reason`.
- Multiple trust methods: mean, confidence-weighted, and historical.
- Multiple pruning policies: baseline/no pruning, original lowest-trust MVP, threshold pruning, and hybrid threshold + trust-gap pruning.
- Per-agent roles and model/temperature metadata.
- Retry logic and in-memory response caching for LLM calls.
- Timestamped experiment outputs in `outputs/run_<timestamp>/`.
- Updated plotting script for the new `experiment_summary.csv` format.
- Pytest unit tests for evaluation and trust logic.

## Setup

```bash
pip install -r requirements.txt
export OPENAI_API_KEY="your_api_key"
```

Optional model override:

```bash
export AOG_MODEL="gpt-4o-mini"
```

## Run the default dissertation experiment

```bash
python main.py
```

This runs:

1. `baseline` — no pruning.
2. `lowest_trust_original_mvp` — forced removal of the lowest-trust agent.
3. `threshold_0.50` — only removes agents below trust 0.50.
4. `hybrid_0.50_gap_0.15` — removes the lowest-trust agent only when trust is below 0.50 and the trust gap is at least 0.15.

Add extra thresholds:

```bash
python main.py --trust-thresholds 0.25,0.75 --verbose
```

## Outputs

Each run creates:

```text
outputs/run_<timestamp>/
  config.json
  experiment_summary.csv
  agent_trace.csv
  summary.txt
```

Backwards-compatible copies are also written to the current directory:

```text
experiment_summary.csv
agent_trace.csv
summary.txt
```

## Plot results

```bash
python -c "from plots import run_all_plots; run_all_plots()"
```

Plots are saved to `outputs/plots/`.

## Run tests

```bash
pytest
```

The tests do not call the OpenAI API.