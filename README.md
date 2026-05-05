# Agent-Opinion-Gym

A minimal MVP for the peer-evaluation trust experiment.

## What it does
- Runs 5 agents over 20 puzzles (10 easy, 10 deceptive)
- Uses 3 rounds of reasoning
- Agents score peers with binary trust votes
- Removes the lowest-trust agent before round 3
- Compares against a baseline with no agent removal

## Run
1. Set your OpenAI API key:

```bash
export OPENAI_API_KEY="your_api_key"
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the experiment:

```bash
python main.py
```

## Output
- `mvp_results.csv`
- `baseline_results.csv`

Optional plotting:

```bash
python -c "from plots import run_all_plots; run_all_plots()"
```
