"""Streamlit UI for PawPal+ backed by pawpal_system."""

from datetime import date
from typing import cast

import streamlit as st

from pawpal_system import Frequency, Owner, Pet, Scheduler, Task, format_schedule_lines


def _ensure_owner() -> Owner:
    if "owner" not in st.session_state:
        st.session_state["owner"] = Owner(name="You")
    return st.session_state["owner"]


def main() -> None:
    st.set_page_config(page_title="PawPal+", layout="wide")
    st.title("PawPal+")
    st.caption("Pet care tasks, sorted and checked for time conflicts.")

    owner = _ensure_owner()
    scheduler = Scheduler(owner)

    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("Add a pet")
        with st.form("add_pet_form"):
            pet_name = st.text_input("Pet name")
            species = st.text_input("Species (optional)")
            if st.form_submit_button("Save pet"):
                if pet_name.strip():
                    if pet_name in owner.pets:
                        st.warning("A pet with that name already exists.")
                    else:
                        owner.add_pet(Pet(name=pet_name.strip(), species=species.strip()))
                        st.success(f"Added {pet_name.strip()}.")
                else:
                    st.error("Pet name is required.")

    with col_right:
        st.subheader("Schedule a task")
        pet_names = list(owner.pets.keys())
        if not pet_names:
            st.info("Add a pet first.")
        else:
            with st.form("add_task_form"):
                pet_pick = st.selectbox("Pet", pet_names)
                description = st.text_input("Task description")
                time_val = st.text_input("Time (HH:MM)", value="09:00")
                frequency = st.selectbox("Frequency", ["once", "daily", "weekly"])
                due = st.date_input("Due date", value=date.today())
                if st.form_submit_button("Add task"):
                    if description.strip():
                        pet = owner.get_pet(pet_pick)
                        assert pet is not None
                        pet.add_task(
                            Task(
                                description.strip(),
                                time_val.strip(),
                                frequency=cast(Frequency, frequency),
                                due_date=due,
                            )
                        )
                        st.success("Task added.")
                    else:
                        st.error("Description is required.")

    st.divider()
    st.subheader("Today's schedule")
    today = date.today()
    todays = scheduler.tasks_for_day(today)
    incomplete = scheduler.filter_tasks(todays, completed=False)
    sorted_pairs = scheduler.sort_by_time(incomplete)

    if sorted_pairs:
        st.table(
            [
                {
                    "Time": t.time,
                    "Pet": p.name,
                    "Task": t.description,
                    "Frequency": t.frequency,
                    "Due": str(t.due_date),
                }
                for p, t in sorted_pairs
            ]
        )
    else:
        st.info("No incomplete tasks due today.")

    conflicts = scheduler.detect_conflicts(todays)
    if conflicts:
        for msg in conflicts:
            st.warning(msg)
    else:
        st.success("No time conflicts for today's tasks.")

    with st.expander("Raw schedule lines (debug)"):
        st.code("\n".join(format_schedule_lines(sorted_pairs)) or "(empty)")

    st.divider()
    st.subheader("Mark a task complete")
    pairs = scheduler.iter_tasks()
    if not pairs:
        st.caption("No tasks yet.")
    else:
        labels = [f"{p.name} — {t.description} @ {t.time} ({t.due_date})" for p, t in pairs]
        choice = st.selectbox("Choose task", list(range(len(pairs))), format_func=lambda i: labels[i])
        if st.button("Mark complete / apply recurrence"):
            pet, task = pairs[choice]
            scheduler.complete_task(pet, task, today=today)
            st.success("Updated. Recurring tasks spawn the next occurrence automatically.")
            st.rerun()


if __name__ == "__main__":
    main()
