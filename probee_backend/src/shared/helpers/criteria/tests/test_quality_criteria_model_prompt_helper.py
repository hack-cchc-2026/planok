import pytest

from src.shared.helpers.criteria.quality_criteria_model_prompt_helper import parse_quality_criteria_reply


class TestParseQualityCriteriaReply:
    @pytest.mark.unit
    def test_cleans_dedupes_and_limits_the_criteria_of_known_work_items(self):
        reply = '{"criteria": [{"workItemId": "P1", "texts": [" Fijas al piso ", "Fijas al piso", "ab", "A", "Nivelado", "Sin fisuras", "Bordes limpios", "Extra"]}, {"workItemId": "X", "texts": ["No existe"]}]}'

        assert parse_quality_criteria_reply(reply, {"P1"}) == {"P1": ["Fijas al piso", "Nivelado", "Sin fisuras", "Bordes limpios"]}

    @pytest.mark.unit
    @pytest.mark.parametrize("reply", ["", "texto", '{"criteria": "no"}'])
    def test_an_unreadable_reply_is_none(self, reply):
        assert parse_quality_criteria_reply(reply, {"P1"}) is None
