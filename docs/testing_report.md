# Testing Report

## 1. Automated Test Execution Summary
All automated tests for the Object-Oriented Student Academic Management System were executed using `pytest -v`:

- **Command**: `python -m pytest -v`
- **Collected**: 10 test cases across 4 test modules
- **Passed**: 10
- **Failed**: 0
- **Duration**: `0.06s`

## 2. Test Coverage Breakdown
| Test Category | Module | Cases | Scope Verified |
| :--- | :--- | :---: | :--- |
| OOP Pillars | `tests/test_oop_pillars.py` | 5 | Abstract base instantiation rejection (`Person`, `Reportable`, `AcademicStorage`), `@property` encapsulation guards, UG vs. PG polymorphic grading & pass thresholds, polymorphic `render_polymorphic_reports()` dispatch. |
| Functional & System | `tests/test_academic_system.py` | 1 | Student CRUD, marks entry, session attendance marking, individual/attendance/academic report generation and `.txt` export. |
| File Persistence | `tests/test_storage_csv_txt.py` | 1 | Multi-file CSV (`students.csv`, `marks.csv`, `attendance.csv`) and `records_summary.txt` creation, reload, and subclass preservation (`UndergraduateStudent` vs. `PostgraduateStudent`). |
| Exception & Workflow | `tests/test_exceptions_and_workflows.py` | 3 | Validation/duplicate/not-found/marks/attendance exceptions, corrupt CSV recovery (`FilePersistenceError`), and end-to-end scripted CLI execution. |

## 3. Live Execution Verification
Live application runs captured in `screenshots/`:
- `01_oop_search_and_polymorphism.png`: CSV startup loading (6 students), roll search, and runtime polymorphic report outputs for `Student`, `Examination`, and `Attendance`.
- `02_persistence_and_attendance.png`: Registering postgraduate student `STU207`, persisting across restart, recording session attendance, and deleting the temporary test record.
- `03_reports_and_exceptions.png`: Invalid menu option (`99`) and missing student (`STU999`) recovery alongside generated report card, attendance eligibility report, and class academic report (`reports/`).
- `04_automated_tests_run.png`: Full `pytest -v` pass output.
