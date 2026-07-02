#!/usr/bin/env python3
"""Student Management System (Interview-ready)

Features:
- Add Student
- View All Students
- Search Student(s)
- Update Student Details
- Delete Student
- Calculate Average Marks
- Display Grade (A, B, C, D, Fail)
- Save/Load data to/from a JSON file

Grading scheme (default):
- A:    >= 90
- B:    >= 75
- C:    >= 60
- D:    >= 45
- Fail: <  45

Data persistence:
- Uses a JSON file with a list of students.

Run:
    python student_management_system.py
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from typing import Dict, List, Optional, Sequence


# -----------------------------
# Domain model
# -----------------------------


@dataclass
class Student:
    student_id: str
    name: str
    marks: List[float] = field(default_factory=list)

    def average(self) -> float:
        if not self.marks:
            return 0.0
        return sum(self.marks) / len(self.marks)

    def grade(self) -> str:
        avg = self.average()
        if avg >= 90:
            return "A"
        if avg >= 75:
            return "B"
        if avg >= 60:
            return "C"
        if avg >= 45:
            return "D"
        return "Fail"


# -----------------------------
# Application services
# -----------------------------


class StudentManager:
    def __init__(self) -> None:
        self._students: Dict[str, Student] = {}

    def add_student(self, student: Student) -> None:
        if student.student_id in self._students:
            raise ValueError(f"Student with ID '{student.student_id}' already exists.")
        self._students[student.student_id] = student

    def get_all(self) -> List[Student]:
        return sorted(self._students.values(), key=lambda s: s.student_id)

    def find_by_id(self, student_id: str) -> Optional[Student]:
        return self._students.get(student_id)

    def search(self, query: str) -> List[Student]:
        q = query.strip().lower()
        if not q:
            return []

        results: List[Student] = []
        for s in self._students.values():
            if q in s.student_id.lower() or q in s.name.lower():
                results.append(s)
        return sorted(results, key=lambda s: s.student_id)

    def update_student(self, student_id: str, *, name: Optional[str] = None, marks: Optional[Sequence[float]] = None) -> None:
        student = self._students.get(student_id)
        if not student:
            raise KeyError(f"Student with ID '{student_id}' not found.")

        if name is not None:
            student.name = name
        if marks is not None:
            student.marks = list(marks)

    def delete_student(self, student_id: str) -> None:
        if student_id not in self._students:
            raise KeyError(f"Student with ID '{student_id}' not found.")
        del self._students[student_id]

    # -----------------------------
    # Persistence
    # -----------------------------

    def to_dict_list(self) -> List[dict]:
        return [asdict(s) for s in self.get_all()]

    def load_from_dict_list(self, data: List[dict]) -> None:
        loaded: Dict[str, Student] = {}

        for item in data:
            student_id = str(item.get("student_id", "")).strip()
            name = str(item.get("name", "")).strip()
            marks = item.get("marks", [])

            if not student_id:
                raise ValueError("Invalid student record: missing 'student_id'.")
            if not name:
                raise ValueError(f"Invalid student record for ID '{student_id}': missing 'name'.")

            # Ensure marks are numeric
            cleaned_marks: List[float] = []
            if marks is None:
                marks = []
            if not isinstance(marks, list):
                raise ValueError(f"Invalid marks for ID '{student_id}': expected list.")

            for m in marks:
                try:
                    cleaned_marks.append(float(m))
                except (TypeError, ValueError):
                    raise ValueError(f"Invalid mark '{m}' for ID '{student_id}'. Marks must be numbers.")

            if student_id in loaded:
                raise ValueError(f"Duplicate student_id '{student_id}' in saved file.")

            loaded[student_id] = Student(student_id=student_id, name=name, marks=cleaned_marks)

        self._students = loaded

    def save_to_file(self, path: str) -> None:
        payload = self.to_dict_list()
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

    def load_from_file(self, path: str) -> None:
        if not os.path.exists(path):
            raise FileNotFoundError(f"File '{path}' does not exist.")

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, list):
            raise ValueError("Invalid JSON format: expected a list of students.")

        self.load_from_dict_list(data)


# -----------------------------
# CLI helpers
# -----------------------------


def _prompt_non_empty(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Value cannot be empty. Please try again.")


def _prompt_float_list(prompt: str) -> List[float]:
    """Prompt user for marks. Supports either:
    - comma-separated values (e.g., 10,20,30)
    - space-separated values
    """
    while True:
        raw = input(prompt).strip()
        if not raw:
            return []

        separators = [",", " "]
        # Normalize separators by replacing commas with spaces then split
        normalized = raw.replace(",", " ")
        parts = [p for p in normalized.split() if p]

        marks: List[float] = []
        ok = True
        for p in parts:
            try:
                marks.append(float(p))
            except ValueError:
                ok = False
                break

        if ok:
            return marks

        print("Invalid input. Enter numeric marks separated by spaces or commas (e.g., 85 90 92).")


def _print_student_row(student: Student) -> None:
    avg = student.average()
    grade = student.grade()
    marks_display = ", ".join(f"{m:g}" for m in student.marks) if student.marks else "-"
    print(f"ID: {student.student_id:>8} | Name: {student.name:<20} | Marks: {marks_display:<20} | Avg: {avg:>6.2f} | Grade: {grade}")


def _print_students_table(students: List[Student]) -> None:
    if not students:
        print("No students found.")
        return

    print("\n--- Students ---")
    for s in students:
        _print_student_row(s)
    print("-----------------\n")


def _menu_choice() -> str:
    print(
        "\nStudent Management System\n"
        "1. Add Student\n"
        "2. View All Students\n"
        "3. Search Student\n"
        "4. Update Student Details\n"
        "5. Delete Student\n"
        "6. Calculate Average Marks (by ID)\n"
        "7. Display Grade (by ID)\n"
        "8. Save Data to File (JSON)\n"
        "9. Load Data from File (JSON)\n"
        "0. Exit\n"
    )
    return input("Enter choice: ").strip()


def main() -> None:
    manager = StudentManager()

    # Optional: preload default file if exists
    default_file = "students.json"
    if os.path.exists(default_file):
        try:
            manager.load_from_file(default_file)
            print(f"Loaded existing data from '{default_file}'.")
        except Exception as e:
            print(f"Could not load '{default_file}': {e}")

    while True:
        choice = _menu_choice()

        try:
            if choice == "1":
                student_id = _prompt_non_empty("Enter student ID: ")
                name = _prompt_non_empty("Enter student name: ")
                marks = _prompt_float_list("Enter marks (comma/space-separated) or press Enter for none: ")

                manager.add_student(Student(student_id=student_id, name=name, marks=marks))
                print("Student added successfully.")

            elif choice == "2":
                _print_students_table(manager.get_all())

            elif choice == "3":
                query = _prompt_non_empty("Enter student ID or name to search: ")
                results = manager.search(query)
                _print_students_table(results)

            elif choice == "4":
                student_id = _prompt_non_empty("Enter student ID to update: ")

                student = manager.find_by_id(student_id)
                if not student:
                    raise KeyError(f"Student with ID '{student_id}' not found.")

                print(f"Current record: ID={student.student_id}, Name={student.name}, Marks={student.marks}")

                new_name_raw = input("Enter new name (press Enter to keep current): ").strip()
                new_marks_raw = input("Enter new marks (press Enter to keep current). Example: 85,90,92: ").strip()

                new_name = new_name_raw if new_name_raw else None

                if new_marks_raw:
                    # Reuse parsing logic
                    normalized = new_marks_raw.replace(",", " ")
                    parts = [p for p in normalized.split() if p]
                    marks: List[float] = [float(p) for p in parts]
                    new_marks = marks
                else:
                    new_marks = None

                manager.update_student(student_id, name=new_name, marks=new_marks)
                print("Student updated successfully.")

            elif choice == "5":
                student_id = _prompt_non_empty("Enter student ID to delete: ")
                confirm = input(f"Are you sure you want to delete '{student_id}'? (y/n): ").strip().lower()
                if confirm == "y":
                    manager.delete_student(student_id)
                    print("Student deleted.")
                else:
                    print("Delete cancelled.")

            elif choice == "6":
                student_id = _prompt_non_empty("Enter student ID: ")
                student = manager.find_by_id(student_id)
                if not student:
                    raise KeyError(f"Student with ID '{student_id}' not found.")
                print(f"Average marks for '{student.name}' (ID: {student.student_id}) = {student.average():.2f}")

            elif choice == "7":
                student_id = _prompt_non_empty("Enter student ID: ")
                student = manager.find_by_id(student_id)
                if not student:
                    raise KeyError(f"Student with ID '{student_id}' not found.")
                print(f"Grade for '{student.name}' (ID: {student.student_id}) = {student.grade()}")

            elif choice == "8":
                path = _prompt_non_empty("Enter file path to save (e.g., students.json): ")
                manager.save_to_file(path)
                print(f"Data saved to '{path}'.")

            elif choice == "9":
                path = _prompt_non_empty("Enter file path to load (e.g., students.json): ")
                manager.load_from_file(path)
                print(f"Data loaded from '{path}'.")

            elif choice == "0":
                # Save to default file on exit (optional best practice)
                try:
                    manager.save_to_file(default_file)
                    print(f"Saved data to '{default_file}'. Bye!")
                except Exception:
                    print("Could not save data on exit.")
                break

            else:
                print("Invalid choice. Please select from the menu.")

        except (ValueError, KeyError, FileNotFoundError) as e:
            print(f"Error: {e}")
        except Exception as e:
            # Generic safety net so CLI doesn't crash during demos.
            print(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()

