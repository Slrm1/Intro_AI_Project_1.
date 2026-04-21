"""Automated tests for PawPal+ scheduling logic."""

from datetime import date, timedelta

from pawpal_system import Owner, Pet, Scheduler, Task


def test_mark_complete_updates_status() -> None:
    task = Task("Brush", "09:00", "once")
    assert task.completed is False
    task.mark_complete()
    assert task.completed is True


def test_add_task_increases_pet_task_count() -> None:
    pet = Pet(name="Rex", species="dog")
    assert len(pet.tasks) == 0
    pet.add_task(Task("Walk", "07:00", "once"))
    assert len(pet.tasks) == 1


def test_sort_by_time_chronological_order() -> None:
    owner = Owner(name="Sam")
    pet = Pet(name="Milo")
    owner.add_pet(pet)
    t1 = Task("Late", "16:00", "once")
    t2 = Task("Early", "07:30", "once")
    t3 = Task("Noon", "12:00", "once")
    pet.tasks.extend([t1, t2, t3])
    sched = Scheduler(owner)
    pairs = [(pet, t) for t in pet.tasks]
    sorted_pairs = sched.sort_by_time(pairs)
    assert [t.time for _, t in sorted_pairs] == ["07:30", "12:00", "16:00"]


def test_daily_recurrence_creates_next_day_task() -> None:
    today = date(2026, 4, 10)
    owner = Owner(name="Jordan")
    pet = Pet(name="Sky")
    owner.add_pet(pet)
    feed = Task("Feed", "08:00", "daily", due_date=today)
    pet.add_task(feed)
    sched = Scheduler(owner)
    sched.complete_task(pet, feed, today=today)
    assert feed.completed is True
    tomorrow = today + timedelta(days=1)
    next_tasks = [t for t in pet.tasks if t.due_date == tomorrow and not t.completed]
    assert len(next_tasks) == 1
    assert next_tasks[0].description == "Feed"
    assert next_tasks[0].frequency == "daily"


def test_conflict_detection_duplicate_times() -> None:
    owner = Owner(name="Casey")
    a = Pet(name="PetA")
    b = Pet(name="PetB")
    owner.add_pet(a)
    owner.add_pet(b)
    a.add_task(Task("Task one", "10:00", "once"))
    b.add_task(Task("Task two", "10:00", "once"))
    sched = Scheduler(owner)
    warnings = sched.detect_conflicts(sched.iter_tasks())
    assert len(warnings) == 1
    assert "10:00" in warnings[0]


def test_filter_tasks_by_pet_and_completion() -> None:
    owner = Owner(name="Riley")
    p1 = Pet(name="Dot")
    p2 = Pet(name="Chip")
    owner.add_pet(p1)
    owner.add_pet(p2)
    done = Task("Done thing", "09:00", "once", completed=True)
    todo = Task("Todo thing", "10:00", "once", completed=False)
    p1.add_task(done)
    p2.add_task(todo)
    sched = Scheduler(owner)
    all_pairs = sched.iter_tasks()
    assert len(sched.filter_tasks(all_pairs, pet_name="Dot")) == 1
    assert len(sched.filter_tasks(all_pairs, completed=False)) == 1
