"""CLI demo for PawPal+ logic (Phase 2 / Phase 4 verification)."""

from datetime import date, timedelta

from pawpal_system import Owner, Pet, Scheduler, Task, format_schedule_lines


def main() -> None:
    owner = Owner(name="Alex")
    buddy = Pet(name="Buddy", species="dog")
    nala = Pet(name="Nala", species="cat")
    owner.add_pet(buddy)
    owner.add_pet(nala)

    today = date.today()
    buddy.add_task(
        Task("Morning walk", "08:30", "daily", due_date=today)
    )
    nala.add_task(
        Task("Feed breakfast", "08:30", "daily", due_date=today)
    )
    buddy.add_task(
        Task("Evening walk", "18:00", "once", due_date=today)
    )
    nala.add_task(
        Task("Play session", "12:15", "weekly", due_date=today)
    )

    scheduler = Scheduler(owner)
    todays = scheduler.tasks_for_day(today)
    incomplete_today = scheduler.filter_tasks(todays, completed=False)
    sorted_pairs = scheduler.sort_by_time(incomplete_today)

    print(f"Today's schedule ({today}) - incomplete tasks, sorted by time:\n")
    for line in format_schedule_lines(sorted_pairs):
        print(line)

    conflicts = scheduler.detect_conflicts(todays)
    print()
    if conflicts:
        print("Conflict warnings:")
        for w in conflicts:
            print(f"  ! {w}")
    else:
        print("No time conflicts detected.")

    print("\n--- After marking Buddy's morning walk complete (daily recurrence) ---")
    walk = buddy.tasks[0]
    scheduler.complete_task(buddy, walk, today=today)
    todays_after = scheduler.tasks_for_day(today)
    sorted_after = scheduler.sort_by_time(scheduler.filter_tasks(todays_after, completed=False))
    for line in format_schedule_lines(sorted_after):
        print(line)
    tomorrow = today + timedelta(days=1)
    next_day_tasks = scheduler.tasks_for_day(tomorrow)
    print(f"\nTasks due tomorrow ({tomorrow}):")
    for line in format_schedule_lines(scheduler.sort_by_time(next_day_tasks)):
        print(line)


if __name__ == "__main__":
    main()
