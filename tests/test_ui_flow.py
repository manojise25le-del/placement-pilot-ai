"""End-to-end Streamlit UI flow tests using streamlit.testing.v1.AppTest."""

from pathlib import Path
from streamlit.testing.v1 import AppTest

import config


def test_full_streamlit_user_journey(tmp_path: Path, monkeypatch) -> None:
    """
    Exercise the complete user journey through the real Streamlit app:
    Login -> Dashboard -> Mock Interview Setup -> Question & Follow-up -> Evaluation
    -> Finish Interview -> Interview Results -> Performance.
    """
    test_db = tmp_path / "ui_flow.db"
    monkeypatch.setenv("DATABASE_PATH", str(test_db))
    monkeypatch.setenv("AI_PROVIDER", "demo")
    monkeypatch.setattr(config, "DATABASE_PATH", test_db)
    monkeypatch.setattr(config, "AI_PROVIDER", "demo")

    app_path = Path(__file__).resolve().parent.parent / "app.py"
    at = AppTest.from_file(str(app_path), default_timeout=30)
    at.run()
    assert not at.exception

    assert any("Login" in str(t.label) for t in at.tabs)

    # Create a student in SQLite, then sign in through the Login form
    from database.repository import create_student
    create_student(
        name="Aarav Sharma",
        email="aarav@ise.edu",
        password="password123",
        skills="Java, Python, SQL, OOP",
        db_path=test_db,
    )
    next(ti for ti in at.text_input if ti.label == "Email" and ti.placeholder == "student@college.edu").set_value(
        "aarav@ise.edu"
    )
    next(ti for ti in at.text_input if ti.label == "Password").set_value("password123")
    sign_in_btn = next(b for b in at.button if b.label == "Sign In")
    sign_in_btn.click().run()
    assert not at.exception
    assert at.session_state["student"]["email"] == "aarav@ise.edu"

    # Dashboard -> navigate via top nav_control to Mock Interview (verifies widget state sync)
    nav_widget = next(b for b in at.button_group if b.key == "nav_control")
    nav_widget.set_value("Mock Interview").run()
    assert not at.exception
    assert at.session_state["current_page"] == "Mock Interview"

    # Mock Interview Setup -> launch 3-question interview
    q_count_box = next(sb for sb in at.selectbox if sb.label == "Questions")
    q_count_box.set_value(3).run()
    launch_btn = next(b for b in at.button if b.label.startswith("Start ") and "Mock Interview" in b.label)
    launch_btn.click().run()
    assert not at.exception
    assert "active_interview" in at.session_state

    # Answer Question 1
    at.text_area[0].set_value(
        "ArrayList uses a dynamic array for fast O(1) lookup while LinkedList uses nodes."
    ).run()
    submit_btn = next(b for b in at.button if b.label == "Submit Answer")
    submit_btn.click().run()
    assert not at.exception
    assert len(at.metric) >= 4

    # Proceed to Follow-Up or Next Question
    proceed_btn = next(
        b for b in at.button if "Follow-Up" in b.label or "Next Question" in b.label
    )
    proceed_btn.click().run()
    assert not at.exception

    # Submit second answer
    at.text_area[0].set_value(
        "Because ArrayList keeps contiguous elements in memory, index access is O(1), "
        "whereas LinkedList traverses pointers in O(n) time."
    ).run()
    submit_btn2 = next(b for b in at.button if b.label == "Submit Answer")
    submit_btn2.click().run()
    assert not at.exception

    # Finish interview -> verify BOTH current_page AND nav_control switched to Interview Results
    finish_btn = next(
        b for b in at.button if "Finish" in b.label or "Complete" in b.label
    )
    finish_btn.click().run()
    assert not at.exception
    assert at.session_state["current_page"] == "Interview Results"
    assert at.session_state["nav_control"] == "Interview Results"
    assert "Overall Score" in "\n".join(m.value for m in at.markdown)
    assert len(at.expander) >= 2

    # Switch to Performance page via nav_control
    nav_widget2 = next(b for b in at.button_group if b.key == "nav_control")
    nav_widget2.set_value("Performance").run()
    assert not at.exception
    assert at.session_state["current_page"] == "Performance"
    assert len(at.dataframe) >= 1


def test_student_registration_ui_flow(tmp_path: Path, monkeypatch) -> None:
    """Verify Register creates a new student in SQLite and opens Dashboard."""
    test_db = tmp_path / "ui_reg.db"
    monkeypatch.setenv("DATABASE_PATH", str(test_db))
    monkeypatch.setenv("AI_PROVIDER", "demo")
    monkeypatch.setattr(config, "DATABASE_PATH", test_db)
    monkeypatch.setattr(config, "AI_PROVIDER", "demo")

    app_path = Path(__file__).resolve().parent.parent / "app.py"
    at = AppTest.from_file(str(app_path), default_timeout=30)
    at.run()
    assert not at.exception

    next(ti for ti in at.text_input if ti.label == "Full Name").set_value("Priya Nair")
    next(ti for ti in at.text_input if ti.label == "Email" and ti.placeholder == "priya.nair@ise.edu").set_value(
        "priya.nair@ise.edu"
    )
    next(ti for ti in at.text_input if "Password (min 6" in ti.label).set_value("secure123")
    next(ta for ta in at.text_area if "Technical Skills" in ta.label).set_value("Python, Java, SQL, OOP")

    reg_btn = next(b for b in at.button if b.label == "Create Account")
    reg_btn.click().run()
    assert not at.exception
    assert at.session_state["student"]["name"] == "Priya Nair"
    assert at.session_state["student"]["email"] == "priya.nair@ise.edu"
    assert at.session_state["current_page"] == "Dashboard"
