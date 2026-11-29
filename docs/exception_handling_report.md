# Exception Handling Report

## 1. Exception Hierarchy (`src/exceptions.py`)
```text
Exception
└── AcademicSystemError
    ├── ValidationError          (also ValueError)
    │   ├── InvalidMarksError
    │   └── InvalidAttendanceError
    ├── DuplicateRecordError     (also ValueError)
    ├── RecordNotFoundError      (also KeyError)
    └── FilePersistenceError     (also OSError)
```

## 2. Safeguarded Runtime Scenarios
| Scenario | Trigger | Exception Raised | System Recovery |
| :--- | :--- | :--- | :--- |
| Invalid marks | Score `< 0`, `> max_marks`, `NaN`, `bool`, or text | `InvalidMarksError` | `Subject.marks_obtained` setter rejects mutation; CLI prints `[ERROR]` and returns to menu. |
| Invalid attendance | Negative counts or `attended > total` | `InvalidAttendanceError` | `Attendance.set_counts()` preserves previous valid state; CLI continues running. |
| Invalid roll / name / dept | Blank or malformed roll/name/semester | `ValidationError` | `Person` / `Student` constructor aborts instantiation cleanly before registration. |
| Duplicate roll number | Registering existing `roll_number` | `DuplicateRecordError` | `AcademicSystem.add_student()` refuses duplicate entry without overwriting existing student. |
| Missing record | Querying, updating, deleting, or reporting non-existent roll | `RecordNotFoundError` | Caught by CLI loop; informs user cleanly without stack trace termination. |
| File persistence error | Malformed CSV headers, missing columns, or OS permission error | `FilePersistenceError` | Reported safely on load/save without crashing application loop. |
| Invalid menu option | Non-existent menu selection (e.g., `99`) | Handled branch | Displays valid range `0-10` and re-prompts. |
