# PawPal+

PawPal+ helps a pet owner **register pets**, **schedule care tasks** with a time and recurrence, and **review the day’s plan** with tasks grouped sensibly and checked for scheduling clashes.

## Scenario

You manage multiple pets with different routines. PawPal+ keeps each pet’s tasks in one place, shows what is due **today**, sorts items by clock time, highlights **time conflicts**, and rolls **daily/weekly** items forward after you mark them complete.

## Features

- **Owner / Pet / Task model** — Clear ownership: an `Owner` holds many `Pet` records; each `Pet` holds many `Task` objects (dataclasses for `Task` and `Pet`).
- **Scheduler “brain”** — Collects tasks across pets, filters by day, sorts by `HH:MM`, filters by pet or completion, and surfaces conflict warnings.
- **Recurring tasks** — Completing a `daily` or `weekly` task keeps the original as done and appends the next occurrence (next day or +7 days) with the same time and description.
- **Conflict detection** — If two tasks share the same time (same or different pets), the scheduler returns human-readable warnings instead of failing.
- **CLI demo** — Run `python main.py` to create sample pets/tasks and print a sorted schedule plus conflict and recurrence behavior.
- **Streamlit UI** — Run `streamlit run app.py` for forms to add pets/tasks, a sorted table for today, conflict banners, and marking tasks complete with recurrence applied.

## Smarter Scheduling

The `Scheduler` in `pawpal_system.py` implements:

1. **Sort by time** — Uses a small `HH:MM` parser so `sorted(..., key=...)` orders tasks chronologically.
2. **Filter** — Optional filters for pet name and completion flag.
3. **Conflicts** — Groups tasks by identical `time` string; any group with more than one task becomes a warning line.
4. **Recurrence** — `complete_task` marks the task complete, then for `daily` / `weekly` frequencies appends a new `Task` with an updated `due_date` (`timedelta`).

Tradeoff: conflict checks use **exact time string equality**, not overlapping durations (e.g. a 30‑minute walk vs. a vet slot). See `reflection.md` section **2b. Tradeoffs**.

## Architecture (UML)

**Submitted diagram:** `uml_final.png` (class relationships for Owner, Pet, Task, Scheduler).

**Editable source:** `uml_final.mmd` — open in [Mermaid Live Editor](https://mermaid.live) if you need to tweak the diagram and re-export a PNG.

```mermaid
classDiagram
    Owner "1" --> "*" Pet
    Pet "1" --> "*" Task
    Scheduler --> Owner
```

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
streamlit run app.py
```

## Testing PawPal+

```bash
python -m pytest
```

The suite in `tests/test_pawpal.py` covers: `mark_complete` toggling completion, task counts when adding tasks, chronological `sort_by_time`, **daily recurrence** after `complete_task`, **conflict** warnings for duplicate times, and **filter** behavior by pet and completion.

**Confidence:** ★★★★☆ (4/5) — Core flows and algorithms are covered by fast unit tests; end-to-end Streamlit behavior is exercised manually.

## Demo

Add a screenshot of your running app to your course assets folder, then embed it, for example:

<a href="/course_images/ai110/pawpal_screenshot.png" target="_blank"><img src="/course_images/ai110/pawpal_screenshot.png" title="PawPal App" width="" alt="PawPal App" class="center-block" /></a>

*(Replace `pawpal_screenshot.png` with your file name after you capture the UI.)*

## Project layout

| Path | Role |
|------|------|
| `pawpal_system.py` | Domain model + `Scheduler` |
| `main.py` | Terminal demo |
| `app.py` | Streamlit front end |
| `tests/test_pawpal.py` | `pytest` suite |
| `reflection.md` | Design + AI collaboration notes |
| `uml_final.png` | Final UML image (rubric) |
| `uml_final.mmd` | Mermaid source for the same diagram |
