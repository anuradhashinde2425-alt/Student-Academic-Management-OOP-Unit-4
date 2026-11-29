# Technical Documentation

## 1. Architecture Overview
The application separates concerns cleanly across four packages/modules under `src/`:
- `src/exceptions.py`: Typed exception hierarchy inheriting Python standard error classes.
- `src/models.py`: Domain object model (`Person`, `Reportable`, `Subject`, `Attendance`, `Examination`, `Student`, `UndergraduateStudent`, `PostgraduateStudent`).
- `src/storage.py`: Persistence abstraction (`AcademicStorage`) implemented by `CSVFileStorage` (`data/students.csv`, `data/marks.csv`, `data/attendance.csv`) and `TextFileStorage` (`data/records_summary.txt`, `reports/*.txt`).
- `src/academic_system.py`: Application service facade (`AcademicSystem`) and polymorphic reporting helper (`render_polymorphic_reports`).
- `src/cli.py` & `main.py`: Interactive command-line interface and entry point.

## 2. CSV & Text Persistence Format
- `data/students.csv`: `roll_number,name,department,program_type,semester`
- `data/marks.csv`: `roll_number,subject_code,subject_name,marks_obtained,max_marks`
- `data/attendance.csv`: `roll_number,attended_classes,total_classes,attendance_percentage,status`
- `data/records_summary.txt`: Human-readable synchronized ledger summarizing every student's academic metrics and attendance status.
- `reports/`: Generated `student_report_<ROLL>.txt`, `attendance_report.txt`, and `academic_report.txt`.

## 3. Running Independently
```bash
cd "python unit 4"
python main.py
```
Optional CLI flags:
- `--data-dir <path>`: Custom CSV/Text directory (default: `data/`)
- `--reports-dir <path>`: Custom report output directory (default: `reports/`)
