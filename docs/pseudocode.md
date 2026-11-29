# Pseudocode

## 1. Add Student (`AcademicSystem.add_student`)
```text
METHOD AcademicSystem.add_student(roll, name, dept, marks, program_type, semester, att, tot)
    normalized_roll <- UPPER(TRIM(roll))
    IF normalized_roll IN self._students THEN
        RAISE DuplicateRecordError
    END IF

    IF LOWER(program_type) STARTS WITH "post" THEN
        student <- NEW PostgraduateStudent(normalized_roll, name, dept, marks, semester, att, tot)
    ELSE
        student <- NEW UndergraduateStudent(normalized_roll, name, dept, marks, semester, att, tot)
    END IF

    self._students[student.roll_number] <- student
    CALL self.save_records()
    RETURN student
END METHOD
```

## 2. Search Student (`AcademicSystem.search_student`)
```text
METHOD AcademicSystem.search_student(query, by)
    IF LOWER(by) == "roll" THEN
        key <- UPPER(TRIM(query))
        IF key NOT IN self._students THEN
            RAISE RecordNotFoundError
        END IF
        RETURN self._students[key]
    ELSE IF LOWER(by) == "name" THEN
        RETURN SORTED [s FOR s IN self._students.values() IF LOWER(query) IN LOWER(s.name)]
    ELSE IF LOWER(by) == "department" THEN
        RETURN SORTED [s FOR s IN self._students.values() IF LOWER(query) IN LOWER(s.department)]
    ELSE
        RAISE ValueError
    END IF
END METHOD
```

## 3. Polymorphic Grade Calculation (`Student` & `PostgraduateStudent`)
```text
METHOD Student.calculate_grade()
    avg <- self._examination.calculate_average()
    IF avg >= 90 RETURN "A+"
    ELSE IF avg >= 80 RETURN "A"
    ELSE IF avg >= 70 RETURN "B+"
    ELSE IF avg >= 60 RETURN "B"
    ELSE IF avg >= 50 RETURN "C"
    ELSE IF avg >= self.PASS_THRESHOLD (40) RETURN "D"
    ELSE RETURN "F"
END METHOD

METHOD PostgraduateStudent.calculate_grade()  // Polymorphic Override
    avg <- self._examination.calculate_average()
    IF avg >= 85 RETURN "A+ (Distinction)"
    ELSE IF avg >= 75 RETURN "A"
    ELSE IF avg >= 65 RETURN "B+"
    ELSE IF avg >= 55 RETURN "B"
    ELSE IF avg >= self.PASS_THRESHOLD (50) RETURN "C"
    ELSE RETURN "F"
END METHOD
```

## 4. Attendance Tracking (`Attendance` & `AcademicSystem.record_attendance`)
```text
METHOD Attendance.set_counts(attended, total)
    VALIDATE attended >= 0 AND total >= 0 AND attended <= total
    self._attended_classes <- attended
    self._total_classes <- total
END METHOD

METHOD Attendance.mark_session(present)
    INCREMENT self._total_classes BY 1
    IF present THEN INCREMENT self._attended_classes BY 1
END METHOD

METHOD AcademicSystem.record_attendance(roll, attended, total, present)
    student <- self.search_student(roll, by="roll")
    IF present IS NOT NULL THEN
        CALL student.attendance.mark_session(present)
    ELSE
        CALL student.record_attendance(attended, total)
    END IF
    CALL self.save_records()
    RETURN student
END METHOD
```

## 5. Multi-Backend Save (`AcademicSystem.save_records`)
```text
METHOD AcademicSystem.save_records()
    FOR EACH backend IN [self.csv_storage, self.text_storage] DO
        CALL backend.save(self._students)   // Polymorphic AcademicStorage.save()
    END FOR
END METHOD
```
