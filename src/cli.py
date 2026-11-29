"""Interactive OOP command-line application for Student Academic Management."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from src.academic_system import AcademicSystem, render_polymorphic_reports
from src.exceptions import AcademicSystemError
from src.storage import DEFAULT_DATA_DIR, DEFAULT_REPORTS_DIR

DEFAULT_SUBJECTS: tuple[str, ...] = (
    "Object Oriented Programming",
    "Data Structures",
    "Database Management",
    "Operating Systems",
    "Software Engineering",
)


def print_menu() -> None:
    print("\nMain Menu:")
    print("  [ 1] Add Student Record (UG / PG)")
    print("  [ 2] Search Student (Roll / Name)")
    print("  [ 3] Update Student Profile")
    print("  [ 4] Delete Student Record")
    print("  [ 5] Enter / Update Student Marks")
    print("  [ 6] Record Attendance (Counts or Session)")
    print("  [ 7] Display Individual Student Report Card")
    print("  [ 8] Generate Attendance Report")
    print("  [ 9] Generate Class Academic Report")
    print("  [10] Demonstrate OOP Polymorphism View")
    print("  [ 0] Save & Exit")


def _prompt_marks(input_fn: Callable[[str], str]) -> dict[str, float]:
    raw = input_fn("Enter comma-separated subjects (Enter for default 5 subjects): ").strip()
    subjects = [s.strip() for s in raw.split(",") if s.strip()] if raw else list(DEFAULT_SUBJECTS)
    marks: dict[str, float] = {}
    for subj in subjects:
        marks[subj] = float(input_fn(f"  Mark for {subj} (0-100): ").strip())
    return marks


def run_cli(
    data_dir: str | Path = DEFAULT_DATA_DIR,
    reports_dir: str | Path = DEFAULT_REPORTS_DIR,
    input_fn: Callable[[str], str] = input,
) -> None:
    system = AcademicSystem(data_dir=data_dir, reports_dir=reports_dir)
    print("\n" + "=" * 72)
    print("   STUDENT ACADEMIC MANAGEMENT SYSTEM (OBJECT-ORIENTED ARCHITECTURE)")
    print("=" * 72)

    try:
        count = system.load_records()
        print(f"Loaded {count} student record(s) from CSV storage.")
    except AcademicSystemError as exc:
        print(f"[ERROR] Startup load failed: {exc}")

    while True:
        print_menu()
        try:
            choice = input_fn("\nSelect option: ").strip()
        except (EOFError, KeyboardInterrupt):
            system.save_records()
            print("\nSaved records. Exiting.")
            break

        try:
            if choice == "1":
                roll = input_fn("Roll Number (e.g., STU201): ")
                name = input_fn("Student Name: ")
                dept = input_fn("Department: ")
                program = input_fn("Program Type [Undergraduate/Postgraduate] (Enter for UG): ").strip() or "Undergraduate"
                sem = int(input_fn("Semester (1-8): ").strip())
                marks = _prompt_marks(input_fn)
                attended = int(input_fn("Attended Classes: ").strip())
                total = int(input_fn("Total Classes: ").strip())
                created = system.add_student(
                    roll_number=roll,
                    name=name,
                    department=dept,
                    marks=marks,
                    program_type=program,
                    semester=sem,
                    attended_classes=attended,
                    total_classes=total,
                )
                print(f"[SUCCESS] Registered {created.get_role()}: {created.get_summary()}")

            elif choice == "2":
                mode = input_fn("Search by Roll (R) or Name (N)? [R/N]: ").strip().upper()
                if mode == "N":
                    matches = system.search_student(input_fn("Name query: "), by="name")
                    if not matches:
                        print("[INFO] No matching students found.")
                    else:
                        for idx, st in enumerate(matches, start=1):  # type: ignore[arg-type]
                            print(f"  {idx}. {st.get_summary()}")
                else:
                    st = system.search_student(input_fn("Roll Number: "), by="roll")
                    print(st.get_summary())  # type: ignore[union-attr]

            elif choice == "3":
                roll = input_fn("Roll Number to update: ")
                current = system.search_student(roll, by="roll")
                print("Press Enter to preserve current value.")
                new_name = input_fn(f"Name [{current.name}]: ").strip() or None  # type: ignore[union-attr]
                new_dept = input_fn(f"Department [{current.department}]: ").strip() or None  # type: ignore[union-attr]
                raw_sem = input_fn(f"Semester [{current.semester}]: ").strip()  # type: ignore[union-attr]
                new_sem = int(raw_sem) if raw_sem else None
                updated = system.update_student(roll, name=new_name, department=new_dept, semester=new_sem)
                print(f"[SUCCESS] Updated: {updated.get_summary()}")

            elif choice == "4":
                roll = input_fn("Roll Number to delete: ")
                confirm = input_fn(f"Confirm deletion of '{roll.strip().upper()}'? [y/N]: ").strip().lower()
                if confirm == "y":
                    removed = system.delete_student(roll)
                    print(f"[SUCCESS] Deleted {removed.roll_number} ({removed.name}).")
                else:
                    print("[INFO] Deletion cancelled.")

            elif choice == "5":
                roll = input_fn("Roll Number: ")
                marks = _prompt_marks(input_fn)
                updated = system.enter_marks(roll, marks)
                print(f"[SUCCESS] Marks updated. Avg: {updated.calculate_average():.2f}% | Grade: {updated.calculate_grade()}")

            elif choice == "6":
                roll = input_fn("Roll Number: ")
                mode = input_fn("Update full counts (C) or mark single session (S)? [C/S]: ").strip().upper()
                if mode == "S":
                    status = input_fn("Present? [y/n]: ").strip().lower() == "y"
                    updated = system.record_attendance(roll, present=status)
                else:
                    att = int(input_fn("Attended Classes: ").strip())
                    tot = int(input_fn("Total Classes: ").strip())
                    updated = system.record_attendance(roll, attended_classes=att, total_classes=tot)
                print(f"[SUCCESS] {updated.attendance.display_report()}")

            elif choice == "7":
                roll = input_fn("Roll Number: ")
                print("\n" + system.display_report(roll, save_to_file=True))
                print(f"[SUCCESS] Report saved to '{Path(reports_dir) / f'student_report_{roll.strip().upper()}.txt'}'.")

            elif choice == "8":
                print("\n" + system.generate_attendance_report(save_to_file=True))

            elif choice == "9":
                print("\n" + system.generate_academic_report(save_to_file=True))

            elif choice == "10":
                roll = input_fn("Enter Roll Number for polymorphic inspection: ")
                st = system.search_student(roll, by="roll")
                reports = render_polymorphic_reports([st, st.examination, st.attendance])  # type: ignore[list-item, union-attr]
                print("\n--- Polymorphic Reportable Outputs ---")
                for output in reports:
                    print(output)
                    print("-" * 40)

            elif choice == "0":
                system.save_records()
                print(f"[SUCCESS] Saved {len(system.students)} record(s). Goodbye!")
                break

            else:
                print(f"[ERROR] Invalid option '{choice}'. Please choose 0-10.")

        except (AcademicSystemError, ValueError, KeyError, OSError) as exc:
            print(f"[ERROR] {exc}")
            print("Operation aborted safely; returning to menu.")
