import pytest

from src.shared.helpers.plans.zone_model_prompt_helper import parse_zone_reply


class TestParseZoneReply:
    @pytest.mark.unit
    def test_keeps_only_known_work_items_and_zones(self):
        reply = 'Claro: {"assignments": [{"workItemId": "P1", "zoneId": "z1"}, {"workItemId": "P2", "zoneId": "z9"}, {"workItemId": "X", "zoneId": "z1"}, {"workItemId": "P3", "zoneId": null}]}'

        assert parse_zone_reply(reply, {"P1", "P2", "P3"}, {"z1", "z2"}) == {"P1": "z1"}

    @pytest.mark.unit
    @pytest.mark.parametrize("reply", ["sin json", '{"assignments": 3}', "{roto"])
    def test_an_unreadable_reply_is_none(self, reply):
        assert parse_zone_reply(reply, {"P1"}, {"z1"}) is None
