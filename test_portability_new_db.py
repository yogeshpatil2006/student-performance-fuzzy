"""
Portability and Fresh-Database Test Script
Verifies that:
1. When data/student_performance.db does not exist, it is automatically created.
2. When the data directory does not exist, it is automatically created.
3. All SQLite tables and indexes are created automatically.
4. The Streamlit app starts cleanly with an empty database.
5. A new evaluation can be performed and persisted into the fresh SQLite database.
6. The user's existing real database remains untouched.
"""

import os
import shutil
import tempfile
import gc
from pathlib import Path
import sqlite3
from streamlit.testing.v1 import AppTest

def test_fresh_database_lifecycle():
    real_db_path = Path("data/student_performance.db").resolve()
    real_db_exists_before = real_db_path.exists()
    real_db_mtime_before = real_db_path.stat().st_mtime if real_db_exists_before else None

    # Create an isolated temporary directory simulating a brand new machine / clone
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp_dir:
        temp_dir_path = Path(temp_dir)
        fresh_data_dir = temp_dir_path / "data"
        fresh_db_path = fresh_data_dir / "student_performance.db"

        # 1. Assert neither the directory nor the db exists yet
        assert not fresh_data_dir.exists(), "Temporary data directory should not exist yet"
        assert not fresh_db_path.exists(), "Temporary DB file should not exist yet"
        print("[STEP 1 PASSED] Verified directory and DB do not exist initially.")

        # Set environment variable to point to the isolated new DB
        os.environ["STUDENT_DB_PATH"] = str(fresh_db_path)

        import database
        # 2. Trigger init_db() to test automatic creation
        database.init_db()

        # Assert data folder and database file were created automatically
        assert fresh_data_dir.exists(), "data folder was not automatically created!"
        assert fresh_db_path.exists(), "student_performance.db was not automatically created!"
        print(f"[STEP 2 PASSED] Automatic creation of data folder and DB file verified at: {fresh_db_path}")

        # 3. Verify SQLite tables and indexes exist in the fresh DB
        with sqlite3.connect(str(fresh_db_path)) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [row[0] for row in cursor.fetchall()]
            assert "students" in tables, "Table 'students' missing!"
            assert "evaluations" in tables, "Table 'evaluations' missing!"

            cursor.execute("SELECT name FROM sqlite_master WHERE type='index';")
            indexes = [row[0] for row in cursor.fetchall()]
            assert "idx_evaluations_student_id" in indexes, "Index 'idx_evaluations_student_id' missing!"
            assert "idx_evaluations_created_at" in indexes, "Index 'idx_evaluations_created_at' missing!"

            # Check demo student
            cursor.execute("SELECT student_id, name FROM students;")
            students = cursor.fetchall()
            assert len(students) >= 1, "Initial demo student was not seeded!"
            print(f"[STEP 3 PASSED] All tables and indexes exist. Demo student found: {students[0]}")

        # 4. Test Streamlit application startup and evaluation flow on the fresh database
        print("[STEP 4] Running Streamlit AppTest on the fresh empty database...")
        at = AppTest.from_file("app.py", default_timeout=15)
        at.run()
        assert not at.exception, f"App crashed on startup with fresh DB: {at.exception}"

        # Login
        at.text_input[0].set_value("student")
        at.text_input[1].set_value("student123")
        at.button[0].click().run()
        assert not at.exception, f"Login failed: {at.exception}"
        assert at.session_state["logged_in"], "User should be logged in"

        # Check evaluations count before
        evals_before = database.get_evaluations()
        assert len(evals_before) == 0, f"Expected 0 evaluations in fresh DB, found {len(evals_before)}"

        # Perform evaluation
        at.button(key="preset_high").click().run()
        assert not at.exception, f"Preset selection failed: {at.exception}"
        at.button(key="btn_evaluate").click().run()
        assert not at.exception, f"Evaluate button failed: {at.exception}"
        assert at.session_state["has_evaluated"], "has_evaluated should be True"

        # Check evaluations count after
        evals_after = database.get_evaluations()
        assert len(evals_after) == 1, f"Expected 1 saved evaluation, found {len(evals_after)}"
        saved = evals_after[0]
        assert saved["performance_score"] > 0, "Saved evaluation score should be > 0"
        print(f"[STEP 4 PASSED] App successfully evaluated and saved record #{saved['id']} to fresh DB!")
        print(f"               Score: {saved['performance_score']}, Category: {saved['performance_category']}")

        # Perform cleanup in memory
        del at
        gc.collect()

        # Clear environment variable
        del os.environ["STUDENT_DB_PATH"]

    # 5. Verify existing real database was NOT modified or deleted
    if real_db_exists_before:
        assert real_db_path.exists(), "Real database was deleted!"
        assert real_db_path.stat().st_mtime == real_db_mtime_before, "Real database was modified during testing!"
        print(f"[STEP 5 PASSED] Real database at {real_db_path} is completely intact and untouched.")

    print("\n[ALL PORTABILITY TESTS PASSED SUCCESSFULLY!]")

if __name__ == "__main__":
    test_fresh_database_lifecycle()
