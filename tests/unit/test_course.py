"""Submission handling at the course boundary."""
from unittest.mock import Mock, patch

from app.correct.course import course


def test_missing_assignment_skips_only_affected_submission():
    def submission(name):
        return Mock(assignment={"name": name, "group_category_id": None},
                    user={"login_id": "student"})

    unknown = submission("kmom07/10")
    known = submission("kmom01")
    canvas = Mock()
    canvas.get_course.return_value.get_multiple_submissions.return_value = [unknown, known]
    config = {"ignore_assignments": [], "assignment_folders": {"kmom01": ["src"]}}

    with patch("app.correct.course.current_app", Mock()) as app, \
            patch("app.correct.course.Config", return_value=config), \
            patch("app.correct.course.DbwebbManager") as manager, \
            patch("app.correct.course.grader.grade_submission") as grade:
        course(canvas, 1, "python")

    manager.assert_called_once_with("python", known.assignment, known, config)
    grade.assert_called_once_with(known, manager.return_value.test.return_value)
    app.logger.error.assert_called_once()
    assert "kmom07/10" in str(app.logger.error.call_args)
