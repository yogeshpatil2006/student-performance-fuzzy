"""
Automated unit and integration test for Streamlit AppTest verification.
Tests Bug 1 (auto-eval prevention, empty states, presets) and Bug 2 (KeyError: score prevention, history structure).
"""

from streamlit.testing.v1 import AppTest

def test_complete_flow():
    at = AppTest.from_file("app.py", default_timeout=15)
    at.run()
    assert not at.exception, f"App crashed on start: {at.exception}"

    # Step 1: Check Login Screen
    assert not at.session_state['logged_in'], "Should not be logged in initially"
    
    # Fill in login form
    at.text_input[0].set_value("student")
    at.text_input[1].set_value("student123")
    at.button[0].click().run()
    assert not at.exception, f"Login submit failed: {at.exception}"
    assert at.session_state['logged_in'], "User should now be logged in"

    # Step 2: Verify Initial Dashboard State (BUG 1 verification)
    assert not at.session_state['has_evaluated'], "has_evaluated must be False upon login"
    assert at.session_state['attendance'] == 75, "Attendance default should be 75"
    assert at.session_state['internal'] == 68, "Internal default should be 68"
    assert at.session_state['assignment'] == 72, "Assignment default should be 72"
    assert at.session_state['study_hours'] == 5, "Study hours default should be 5"
    assert len(at.session_state['evaluation_history']) == 0, "History should be empty initially"

    # Check for empty state text
    page_text = " ".join([m.value for m in at.markdown])
    assert "Ready to evaluate" in page_text, "Should display 'Ready to evaluate' placeholder card"
    assert "Enter academic details and click" in page_text, "Should display prompt instructions"
    assert "Calculated via Centroid" not in page_text, "Defuzzification result must not show before evaluation"

    # Step 3: Test Quick Academic Profile Preset (BUG 1 verification)
    # Click "🌟 High Achiever" button (key="preset_high")
    at.button(key="preset_high").click().run()
    assert not at.exception, f"Preset button failed: {at.exception}"
    assert at.session_state['attendance'] == 92, "Attendance should update to 92"
    assert at.session_state['internal'] == 88, "Internal should update to 88"
    assert at.session_state['assignment'] == 90, "Assignment should update to 90"
    assert at.session_state['study_hours'] == 8, "Study hours should update to 8"
    assert not at.session_state['has_evaluated'], "Preset MUST NOT trigger auto-evaluation"

    page_text = " ".join([m.value for m in at.markdown])
    assert "Ready to evaluate" in page_text, "Still in empty state after selecting preset"
    assert "Calculated via Centroid" not in page_text, "Still no score shown after preset"

    # Step 4: Click Evaluate Performance
    at.button(key="btn_evaluate").click().run()
    assert not at.exception, f"Evaluate button failed: {at.exception}"
    assert at.session_state['has_evaluated'], "has_evaluated should now be True"
    assert len(at.session_state['evaluation_history']) == 1, "History should have 1 item"
    
    # Step 5: Verify History Item Structure (BUG 2 verification)
    entry = at.session_state['evaluation_history'][0]
    assert "score" in entry, "History record must contain lowercase 'score'"
    assert "category" in entry, "History record must contain 'category'"
    assert entry['score'] > 0, f"Score should be > 0, got {entry['score']}"
    assert entry['category'] in ["Good", "Excellent"], f"Expected Good or Excellent, got {entry['category']}"

    page_text = " ".join([m.value for m in at.markdown])
    assert "Calculated via Centroid" in page_text, "Score card should now be rendered"

    # Step 6: Test Reset / New Evaluation
    at.button(key="btn_reset_eval").click().run()
    assert not at.exception, f"Reset button failed: {at.exception}"
    assert not at.session_state['has_evaluated'], "has_evaluated should be False after reset"
    assert at.session_state['attendance'] == 75, "Attendance should reset to 75"

    page_text = " ".join([m.value for m in at.markdown])
    assert "Ready to evaluate" in page_text, "Should return to 'Ready to evaluate' after reset"

    # Step 7: Evaluate a second time and check history & stats (BUG 2 verification)
    at.button(key="btn_evaluate").click().run()
    assert not at.exception, f"Second evaluate failed: {at.exception}"
    assert len(at.session_state['evaluation_history']) == 2, "History should now have 2 records"
    for h in at.session_state['evaluation_history']:
        assert "score" in h, "Each record must have 'score' key"
        assert isinstance(h["score"], (int, float)), "Score must be numeric"

    # Step 8: Clear History
    at.button(key="btn_clear_hist").click().run()
    assert not at.exception, f"Clear history failed: {at.exception}"
    assert len(at.session_state['evaluation_history']) == 0, "History should be empty after clear"
    
    page_text = " ".join([m.value for m in at.markdown])
    assert "No evaluations yet" in page_text, "Should show 'No evaluations yet' message"

    print("ALL TESTS PASSED SUCCESSFULLY! Both Bug 1 and Bug 2 are completely resolved.")

if __name__ == "__main__":
    test_complete_flow()
