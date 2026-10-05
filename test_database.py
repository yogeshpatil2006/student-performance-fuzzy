"""
Unit and integration tests for database.py
Verifies:
  - Database table creation
  - Student registration and uniqueness constraint
  - Evaluation persistence
  - Foreign key constraint and cascade deletion
  - Dashboard analytics queries
  - Database backup functionality
"""

import os
from pathlib import Path
import database

def test_database():
    print("--- 1. Testing DB Initialization ---")
    database.init_db()
    db_path = database.get_db_path()
    assert db_path.exists(), f"Database file not found at {db_path}"
    print(f"Database initialized at: {db_path}")

    print("\n--- 2. Testing Student Registration ---")
    # Add test students
    ok, msg = database.add_student("TEST001", "Priya Nair", "MSc Computer Science")
    assert ok, f"Failed to add student: {msg}"
    print("Added student TEST001:", msg)

    # Test duplicate prevention
    ok_dup, msg_dup = database.add_student("TEST001", "Priya Nair Duplicate", "MSc CS")
    assert not ok_dup, "Duplicate student ID was incorrectly allowed!"
    print("Duplicate prevention verified:", msg_dup)

    # Add second student
    ok2, msg2 = database.add_student("TEST002", "Rohan Mehta", "MCA")
    assert ok2, f"Failed to add student 2: {msg2}"

    students = database.get_all_students()
    s_ids = [s["student_id"] for s in students]
    assert "TEST001" in s_ids and "TEST002" in s_ids, f"Students not found in list: {s_ids}"
    print(f"Total students in DB: {len(students)}")

    print("\n--- 3. Testing Evaluation Insertion ---")
    ok_eval, eval_msg, eval_id = database.add_evaluation(
        student_id="TEST001",
        attendance=85.0,
        internal_marks=80.0,
        assignment_marks=78.0,
        study_hours=6.0,
        performance_score=82.5,
        performance_category="Good",
        recommendation="Consistent study habits and good participation."
    )
    assert ok_eval, f"Failed to save evaluation: {eval_msg}"
    assert eval_id is not None, "Evaluation ID should not be None"
    print(f"Saved evaluation #{eval_id}: {eval_msg}")

    # Test invalid student_id rejected by foreign key / check
    ok_invalid, invalid_msg, _ = database.add_evaluation(
        student_id="NON_EXISTENT_999",
        attendance=50, internal_marks=50, assignment_marks=50, study_hours=3,
        performance_score=50, performance_category="Average", recommendation="None"
    )
    assert not ok_invalid, "Invalid student_id was incorrectly allowed!"
    print("Foreign key enforcement verified:", invalid_msg)

    print("\n--- 4. Testing Analytics ---")
    analytics = database.get_dashboard_analytics()
    assert analytics["total_students"] >= 2
    assert analytics["total_evaluations"] >= 1
    assert analytics["average_score"] > 0
    print("Analytics computed successfully:", analytics)

    print("\n--- 5. Testing Evaluation Retrieval & Filtering ---")
    evals = database.get_evaluations(student_id="TEST001")
    assert len(evals) >= 1
    assert evals[0]["student_name"] == "Priya Nair"
    print(f"Found {len(evals)} evaluation(s) for TEST001")

    print("\n--- 6. Testing Foreign Key Cascade Deletion ---")
    ok_del, del_msg = database.delete_student("TEST001")
    assert ok_del, f"Failed to delete student: {del_msg}"
    print("Deleted student TEST001:", del_msg)

    # Confirm evaluations were also deleted
    evals_after = database.get_evaluations(student_id="TEST001")
    assert len(evals_after) == 0, "Evaluations for deleted student still exist!"
    print("Cascade deletion verified: 0 evaluations remaining for TEST001.")

    print("\n--- 7. Testing Online Backup ---")
    ok_bk, bk_path = database.backup_database()
    assert ok_bk, f"Backup failed: {bk_path}"
    assert Path(bk_path).exists(), f"Backup file not found at {bk_path}"
    print(f"Online backup created successfully: {bk_path}")

    # Clean up test student 2
    database.delete_student("TEST002")

    print("\n[SUCCESS] ALL DATABASE TESTS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    test_database()
