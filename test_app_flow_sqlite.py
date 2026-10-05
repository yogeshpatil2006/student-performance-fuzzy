"""
Automated end-to-end integration test for upgraded SQLite-backed Streamlit application.
Uses streamlit.testing.v1.AppTest.
"""

from streamlit.testing.v1 import AppTest
import database

def test_app_sqlite_flow():
    # Ensure fresh DB state
    database.init_db()
    
    at = AppTest.from_file("app.py", default_timeout=15)
    at.run()
    assert not at.exception, f"App crashed on startup: {at.exception}"

    # 1. Login flow
    assert not at.session_state['logged_in'], "Should not be logged in initially"
    at.text_input[0].set_value("student")
    at.text_input[1].set_value("student123")
    at.button[0].click().run()
    assert not at.exception, f"Login failed: {at.exception}"
    assert at.session_state['logged_in'], "User should be logged in"

    # 2. Check initial evaluation tab state
    assert not at.session_state['has_evaluated'], "Should not be evaluated on start"
    page_text = " ".join([m.value for m in at.markdown])
    assert "Ready to evaluate" in page_text, "Empty state placeholder should be present"

    # 3. Test preset selection
    at.button(key="preset_high").click().run()
    assert not at.exception, f"Preset failed: {at.exception}"
    assert at.session_state['attendance'] == 92, "Attendance should be 92"
    assert not at.session_state['has_evaluated'], "Preset must not auto-evaluate"

    # 4. Perform Evaluation and save to SQLite
    eval_count_before = len(database.get_evaluations())
    at.button(key="btn_evaluate").click().run()
    assert not at.exception, f"Evaluate button failed: {at.exception}"
    assert at.session_state['has_evaluated'], "has_evaluated should now be True"

    eval_count_after = len(database.get_evaluations())
    assert eval_count_after == eval_count_before + 1, "Evaluation should have been saved to SQLite"
    
    page_text = " ".join([m.value for m in at.markdown])
    assert "Performance Score" in page_text, "Score card should be visible"
    assert "Defuzzified via Centroid Method" in page_text, "Defuzzification note should be visible"

    # 5. Test Reset
    at.button(key="btn_reset_eval").click().run()
    assert not at.exception, f"Reset button failed: {at.exception}"
    assert not at.session_state['has_evaluated'], "has_evaluated should be False after reset"
    assert at.session_state['attendance'] == 75, "Attendance should be reset to default 75"

    # 6. Verify database analytics
    analytics = database.get_dashboard_analytics()
    assert analytics['total_students'] >= 1, "Should have registered students"
    assert analytics['total_evaluations'] >= 1, "Should have evaluations"

    print("[SUCCESS] Full SQLite Streamlit AppTest passed completely!")

if __name__ == "__main__":
    test_app_sqlite_flow()
