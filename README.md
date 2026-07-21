# The ARC AGI Knight Rises

This repository preserves the prompts and run evidence from a coordinated attempt at all 25 ARC-AGI-3 games.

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
