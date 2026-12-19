from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.not_found_exception import NotFoundException
from src.core.guards.tests.role_headers_support import principal_for
from src.modules.evidence.services.update_evidence_service import UpdateEvidenceService
from src.shared.enums.result_enum import Result

ACTOR = principal_for("auditor", "Nico")


def build_evidence_model() -> SimpleNamespace:
    return SimpleNamespace(
        id="E5",
        work_item_id="P07",
        auditor="Nico",
        result="cumple",
        criteria_met=[],
        comment="",
        status="pendiente",
    )


def build_work_item_model() -> SimpleNamespace:
    return SimpleNamespace(
        id="P07",
        zone_id="z-stage",
        name="Telón",
        weight_bp=500,
        planned_date="2026-12-17",
        criteria=["Instalado", "Opera"],
    )


def build_service(evidence: SimpleNamespace | None):
    find_evidence = AsyncMock()
    find_evidence.execute.return_value = evidence
    find_work_item = AsyncMock()
    find_work_item.execute.return_value = build_work_item_model()
    update_details = AsyncMock()
    update_details.execute.side_effect = lambda model, result, criteria, comment: model
    service = UpdateEvidenceService(find_evidence, find_work_item, update_details)

    return service, find_evidence, find_work_item


class TestUpdateEvidenceService:
    @pytest.mark.unit
    async def test_looks_up_the_evidence_and_the_work_item_in_the_given_project(self):
        service, find_evidence, find_work_item = build_service(build_evidence_model())

        await service.execute(ACTOR, "p2", "E5", Result.OBSERVED, ["Instalado"], None)

        find_evidence.execute.assert_awaited_once_with(ACTOR.tenant_id, "p2", "E5")
        find_work_item.execute.assert_awaited_once_with(ACTOR.tenant_id, "p2", "P07")

    @pytest.mark.unit
    async def test_an_evidence_of_another_project_is_not_found(self):
        service, _, _ = build_service(None)

        with pytest.raises(NotFoundException):
            await service.execute(ACTOR, "p2", "E5", Result.OBSERVED, None, None)

    @pytest.mark.unit
    async def test_rejects_criteria_that_do_not_belong_to_the_work_item(self):
        service, _, _ = build_service(build_evidence_model())

        with pytest.raises(BadRequestException):
            await service.execute(ACTOR, "auditorium", "E5", None, ["Pintado"], None)
