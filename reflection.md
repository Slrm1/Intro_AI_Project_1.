# PawPal+ — Reflection

## System design — core user actions

1. **Add and manage pets** — Register each pet so care work is always tied to the right animal.
2. **Schedule tasks** — Capture what to do, when (clock time), how often it repeats, and which calendar day it is due.
3. **Review today’s plan** — See incomplete items due today in time order, spot conflicts, and mark work done so recurring items roll forward automatically.

## 1a. Initial design

- **`Task`** — Holds `description`, `time` (`HH:MM`), `frequency` (`once` / `daily` / `weekly`), `completed`, and `due_date`. `mark_complete()` flips completion for one-off bookkeeping.
- **`Pet`** — Holds `name`, optional `species`, and a list of `Task` objects; `add_task` appends work for that pet.
- **`Owner`** — Owns a dictionary of pets by name; supports lookup and listing all pets.
- **`Scheduler`** — Reads tasks through the `Owner`, implements **sort**, **filter**, **conflict detection**, and **`complete_task`** with recurrence side effects so the UI and CLI stay thin.

## 1b. Design changes

- **Added `due_date` on `Task`** — Recurrence and “today’s schedule” need a calendar anchor, not only clock time.
- **Recurrence lives in `Scheduler.complete_task`** — Keeps `Task.mark_complete` simple (only sets `completed`) while the brain decides whether to append the next instance.

## 2b. Tradeoffs

- **Conflicts = identical `time` strings only** — Easy to explain and test, but ignores duration overlaps, travel time between pets, and time zones. A richer model would store start/end datetimes and compare intervals.

## AI strategy (VS Code Copilot / Cursor)

- **Most effective features** — Chat with `#file` context for shaping class boundaries; inline prompts on tricky bits like `sorted` keys for `HH:MM`; generating `pytest` cases from described edge cases.
- **Rejected suggestion pattern** — Putting recurrence inside `Task.mark_complete` would mix “state flip” with “schedule mutation”; keeping recurrence in `Scheduler` preserved a clearer separation of entity vs. orchestration.
- **Separate chat sessions** — One thread for domain model, another for algorithms, and another for tests reduced context mixing and made diffs easier to review.
- **Lead architect mindset** — AI drafts quickly; the human still owns **invariants** (what “conflict” means, where dates live, testable examples) and **integration** (Streamlit `session_state`, CLI demo parity).

## Prompt comparison (optional extension)

*If you compare models for weekly recurrence, document here which answer was more modular and why.*
