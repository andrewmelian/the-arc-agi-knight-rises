# The ARC AGI Knight Rises

[![ARC-AGI-3 scorecard showing a 50.37% score, 111 of 183 levels completed, 9 of 25 environments completed, and 8,185 total actions](assets/arc-agi-3-scorecard.png)](https://arcprize.org/scorecards/731c27ff-b8ca-4e5f-849a-e398137de713)

This repository preserves the prompts and run evidence from a coordinated attempt at all 25 ARC-AGI-3 games.

> **Test the prompts:** Install the official [ARC-AGI Toolkit](https://docs.arcprize.org/toolkit/overview), choose [local or online/API execution](https://docs.arcprize.org/local-vs-online), and configure an [ARC-AGI API key](https://docs.arcprize.org/api-keys) for online scorecards and replays.

## How Codex was used

Codex, powered by GPT-5.6 Sol, was used as both an engineering partner and an experimentation manager:

- Built the benchmark testing and orchestration harness.
- Used Sol Ultra to manage a portfolio of candidate approaches; the best reached 5 of 7 levels after 64 experiments.
- Used Sol Max with a modified [autoresearch](https://github.com/karpathy/autoresearch)-style process to refine the strongest approach, reaching the first 7-of-7 run after another 20 experiments.
- Shifted back to human–AI collaboration when automated optimization plateaued. I synthesized and hand-wrote the next prompt family while Codex supported evaluation and refinement.
- Helped simplify the prompt, evaluate consistency, update orchestration, and coordinate the final 25-game benchmark run.

## Repository contents

### [PROMPT.md](PROMPT.md) — Main prompt

The reusable prompt given to each game-playing agent. It defines the clean-room rules and the agent's persistent `observe → orient → act → reflect` process, including the models used to record goals, environment observations, planned actions, predictions, simulations, and learnings.

### [TASK-PROMPT.md](TASK-PROMPT.md) — Task prompt

The exact task-specific prompt used for the run. It defines the game objective, success and stopping conditions, clean-room restrictions, and the requirement to begin from a fresh one-shot tmux session.

### [ARC-AGI-Run-Logs/](ARC-AGI-Run-Logs/) — Run evidence

The observation and reasoning record produced during the run. It contains:

- 25 per-game `log.md` files documenting the agents' decisions and progress.
- Observation-derived helper programs, searches, maps, and images created while solving individual games.
- Coordinator state and the final terminal summary for the complete 25-game attempt.

The recorded terminal summary reports:

- **25** games completed to a terminal state
- **9** games won and **16** lost
- **111 of 183** total levels completed

## ARC Prize scorecard

The corresponding ARC Prize scorecard provides the external run record and available replays:

**[View scorecard 731c27ff-b8ca-4e5f-849a-e398137de713](https://arcprize.org/scorecards/731c27ff-b8ca-4e5f-849a-e398137de713)**
