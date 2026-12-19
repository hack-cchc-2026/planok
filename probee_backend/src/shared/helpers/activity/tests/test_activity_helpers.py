import pytest

from src.shared.helpers.activity.describe_web_action_helper import describe_web_action
from src.shared.helpers.activity.sanitize_activity_details_helper import sanitize_activity_details


class TestSanitizeActivityDetails:
    @pytest.mark.unit
    def test_hides_secrets_and_base64_files(self):
        details = sanitize_activity_details(
            {"password": "x", "photos": [{"dataBase64": "AAAA", "lat": 1.5}], "note": "ok"}
        )

        assert details == {"password": "[oculto]", "photos": [{"dataBase64": "[oculto]", "lat": 1.5}], "note": "ok"}

    @pytest.mark.unit
    def test_truncates_long_text(self):
        assert sanitize_activity_details("a" * 400).endswith("…")


class TestDescribeWebAction:
    @pytest.mark.unit
    def test_known_and_unknown_actions(self):
        assert describe_web_action("POST", "/evidences") == ("Registró una evidencia", "evidence")
        assert describe_web_action("POST", "/otro") == ("POST /otro", None)
