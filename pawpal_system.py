"""Logic layer for PawPal+: owners, pets, tasks, and scheduling."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Literal, Optional

Frequency = Literal["once", "daily", "weekly"]


def _parse_hhmm(time_str: str) -> tuple[int, int]:
    """Parse 'HH:MM' into hour and minute for sorting."""
    parts = time_str.strip().split(":")
    if len(parts) != 2:
        raise ValueError(f"Time must be 'HH:MM', got {time_str!r}")
    return int(parts[0]), int(parts[1])


@dataclass
class Task:
    """A single care activity for a pet."""

    description: str
    time: str
    frequency: Frequency = "once"
    completed: bool = False
    due_date: date = field(default_factory=date.today)

    def mark_complete(self) -> None:
        """Mark this task as completed."""
        self.completed = True


@dataclass
class Pet:
    """A pet with an attached list of care tasks."""

    name: str
    species: str = ""
    tasks: list[Task] = field(default_factory=list)

    def add_task(self, task: Task) -> None:
        """Append a task to this pet's list."""
        self.tasks.append(task)


@dataclass
class Owner:
    """An owner who manages multiple pets."""

    name: str
    pets: dict[str, Pet] = field(default_factory=dict)

    def add_pet(self, pet: Pet) -> None:
        """Register a pet under this owner."""
        self.pets[pet.name] = pet

    def get_pet(self, name: str) -> Optional[Pet]:
        """Return a pet by name, or None if missing."""
        return self.pets.get(name)

    def all_pets(self) -> list[Pet]:
        """Return all pets owned by this owner."""
        return list(self.pets.values())


class Scheduler:
    """Coordinates tasks across an owner's pets: sort, filter, conflicts, recurrence."""

    def __init__(self, owner: Owner) -> None:
        """Attach this scheduler to an owner."""
        self.owner = owner

    def iter_tasks(self) -> list[tuple[Pet, Task]]:
        """Return (pet, task) pairs for every task."""
        pairs: list[tuple[Pet, Task]] = []
        for pet in self.owner.all_pets():
            for task in pet.tasks:
                pairs.append((pet, task))
        return pairs

    def tasks_for_day(self, day: date) -> list[tuple[Pet, Task]]:
        """Tasks due on a given calendar day (incomplete or complete)."""
        return [(p, t) for p, t in self.iter_tasks() if t.due_date == day]

    def sort_by_time(self, pairs: list[tuple[Pet, Task]]) -> list[tuple[Pet, Task]]:
        """Sort tasks by clock time (HH:MM)."""
        return sorted(pairs, key=lambda pt: _parse_hhmm(pt[1].time))

    def filter_tasks(
        self,
        pairs: list[tuple[Pet, Task]],
        *,
        pet_name: Optional[str] = None,
        completed: Optional[bool] = None,
    ) -> list[tuple[Pet, Task]]:
        """Filter by pet name and/or completion status."""
        out = pairs
        if pet_name is not None:
            out = [(p, t) for p, t in out if p.name == pet_name]
        if completed is not None:
            out = [(p, t) for p, t in out if t.completed is completed]
        return out

    def detect_conflicts(self, pairs: list[tuple[Pet, Task]]) -> list[str]:
        """Warn when two or more tasks share the same time (any pets)."""
        by_time: dict[str, list[tuple[Pet, Task]]] = {}
        for pet, task in pairs:
            by_time.setdefault(task.time, []).append((pet, task))
        warnings: list[str] = []
        for time_key, group in by_time.items():
            if len(group) < 2:
                continue
            names = ", ".join(f"{p.name}: {t.description}" for p, t in group)
            warnings.append(f"Conflict at {time_key} - {names}")
        return warnings

    def complete_task(self, pet: Pet, task: Task, *, today: Optional[date] = None) -> None:
        """Mark a task complete and schedule the next occurrence for recurring tasks."""
        if task not in pet.tasks:
            raise ValueError("Task does not belong to this pet.")
        today = today or date.today()
        task.mark_complete()
        if task.frequency == "once":
            return
        next_due = task.due_date + (
            timedelta(days=1) if task.frequency == "daily" else timedelta(days=7)
        )
        new_task = Task(
            description=task.description,
            time=task.time,
            frequency=task.frequency,
            completed=False,
            due_date=next_due,
        )
        pet.add_task(new_task)


def format_schedule_lines(pairs: list[tuple[Pet, Task]]) -> list[str]:
    """Human-readable lines for terminal or logs."""
    lines: list[str] = []
    for pet, task in pairs:
        status = "done" if task.completed else "todo"
        lines.append(
            f"  [{task.time}] {pet.name}: {task.description} "
            f"({task.frequency}, {status}, due {task.due_date})"
        )
    return lines
