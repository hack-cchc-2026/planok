"""Estados de pago: preparar desde el presupuesto y el avance verificado, enviar, observar y aprobar."""

from datetime import datetime, timezone

import pytest

from src.core.guards.tests.role_headers_support import principal_for
from src.modules.evidence.models.evidence_model import Evidence
from src.modules.evidence.models.evidence_photo_model import EvidencePhoto
from src.shared.constants.tenant_constants import DEMO_TENANT_ID
from test.e2e.project.test_projects_e2e import VIEWER, call, plan_manager
from test.e2e.project_import.test_project_import_e2e import APPROVER, WRITER, create_draft, upload_workbooks

PREPARER = WRITER.model_copy(update={"permissions": {**WRITER.permissions, "budget": ["read", "write"]}})
OWNER = principal_for("mandante", "Marta").model_copy(
    update={"permissions": {**principal_for("mandante").permissions, "budget": ["read", "approve"]}}
)


async def imported_project(factory) -> tuple[str, dict[str, str]]:
    """Proyecto activo importado del presupuesto y la Gantt de prueba (costo directo 2.000 UF).
    Devuelve su id y las partidas por código EDT."""
    project_id = await create_draft(factory)
    await upload_workbooks(factory, project_id)
    proposal = (await call(factory, "GET", f"/projects/{project_id}/imports/proposal", WRITER)).json()
    await call(
        factory,
        "POST",
        f"/projects/{project_id}/imports/apply",
        WRITER,
        json={"project": proposal["project"], "workItems": proposal["workItems"]},
    )
    await call(factory, "PATCH", f"/projects/{project_id}", APPROVER, json={"status": "activo"})
    overview = (await call(factory, "GET", f"/projects/{project_id}")).json()
    return project_id, {item["edtCode"]: item["id"] for item in overview["workItems"]}


async def verify(factory, project_id: str, evidence_id: str, work_item_id: str, day: int, progress_pct=None):
    """Evidencia que cumple, ya verificada por el revisor en diciembre de 2027."""
    reviewed_at = datetime(2027, 12, day, 15, tzinfo=timezone.utc)
    async with factory() as session:
        session.add(
            Evidence(
                tenant_id=DEMO_TENANT_ID,
                project_id=project_id,
                id=evidence_id,
                work_item_id=work_item_id,
                auditor="Daniela",
                result="cumple",
                criteria_met=[],
                comment="",
                flags=[],
                status="verificada",
                registered_at=reviewed_at,
                reviewed_by="Roberto",
                reviewed_at=reviewed_at,
                progress_pct=progress_pct,
                photos=[
                    EvidencePhoto(
                        tenant_id=DEMO_TENANT_ID,
                        project_id=project_id,
                        position=0,
                        url=f"/api/photos/{evidence_id}.jpg",
                        hash=f"{evidence_id}-hash",
                        captured_at=reviewed_at,
                    )
                ],
            )
        )
        await session.commit()


async def prepare(factory, project_id: str, **body):
    return await call(factory, "POST", f"/projects/{project_id}/payment-statements", PREPARER, json=body)


class TestPaymentStatements:
    @pytest.mark.e2e
    async def test_pays_the_verified_progress_and_leaves_the_declared_one_pending(self, two_projects):
        project_id, items = await imported_project(two_projects)
        await verify(two_projects, project_id, "E1", items["2.1"], day=10)

        response = await prepare(two_projects, project_id)

        assert response.status_code == 201
        statement = response.json()
        assert (statement["id"], statement["number"], statement["status"]) == ("EP-1", 1, "borrador")
        assert (statement["cutoffDate"], statement["paymentMode"], statement["currency"]) == ("2027-12-15", "hito", "UF")
        by_code = {line["edtCode"]: line for line in statement["lines"]}
        assert [line["edtCode"] for line in statement["lines"]] == ["1.1", "1.2", "2.1", "2.2", "2.3", "3.1", "3.2"]
        assert (by_code["2.1"]["contractedAmount"], by_code["2.1"]["verifiedPct"], by_code["2.1"]["periodAmount"]) == (
            400,
            100,
            400,
        )
        assert by_code["2.1"]["evidenceIds"] == ["E1"]
        assert (by_code["2.3"]["declaredPct"], by_code["2.3"]["pendingAmount"]) == (70, 280)
        totals = statement["totals"]
        assert (totals["contractedDirectCost"], totals["declaredDirectCost"]) == (2000, 1442.5)
        assert (totals["verifiedDirectCost"], totals["pendingDirectCost"], totals["periodDirectCost"]) == (400, 1042.5, 400)
        assert (totals["overhead"], totals["profit"], totals["net"]) == (52, 28, 480)
        assert (totals["retention"], totals["vat"], totals["totalToPay"]) == (0, 91.2, 571.2)
        assert totals["totalToPayClp"] == round(571.2 * 39500.25)
        assert any("retención" in warning for warning in statement["warnings"])

    @pytest.mark.e2e
    async def test_goes_from_draft_to_submitted_observed_and_approved(self, two_projects):
        project_id, items = await imported_project(two_projects)
        await verify(two_projects, project_id, "E1", items["2.1"], day=10)
        base = f"/projects/{project_id}/payment-statements/EP-1"
        await prepare(two_projects, project_id)

        cannot_approve_draft = await call(two_projects, "POST", f"{base}/review", OWNER, json={"decision": "aprobar"})
        submitted = await call(two_projects, "POST", f"{base}/submit", PREPARER)
        no_reason = await call(two_projects, "POST", f"{base}/review", OWNER, json={"decision": "observar"})
        observed = await call(
            two_projects, "POST", f"{base}/review", OWNER, json={"decision": "observar", "observation": "Falta 2.2"}
        )
        await verify(two_projects, project_id, "E2", items["2.2"], day=12)
        recalculated = await call(two_projects, "POST", f"{base}/recalculate", PREPARER)
        await call(two_projects, "POST", f"{base}/submit", PREPARER)
        approved = await call(two_projects, "POST", f"{base}/review", OWNER, json={"decision": "aprobar"})
        listed = await call(two_projects, "GET", f"/projects/{project_id}/payment-statements", OWNER)

        assert cannot_approve_draft.status_code == 409
        assert (submitted.status_code, submitted.json()["status"], submitted.json()["submittedBy"]) == (200, "enviado", "Dani")
        assert no_reason.status_code == 400
        assert (observed.json()["status"], observed.json()["observation"]) == ("observado", "Falta 2.2")
        assert recalculated.json()["totals"]["periodDirectCost"] == 800
        assert (approved.json()["status"], approved.json()["reviewedBy"]) == ("aprobado", "Marta")
        assert [(item["id"], item["status"]) for item in listed.json()] == [("EP-1", "aprobado")]

    @pytest.mark.e2e
    async def test_the_next_statement_pays_only_the_new_verified_progress(self, two_projects):
        project_id, items = await imported_project(two_projects)
        await verify(two_projects, project_id, "E1", items["2.1"], day=10)
        await prepare(two_projects, project_id, cutoffDate="2027-12-11")
        base = f"/projects/{project_id}/payment-statements"
        await call(two_projects, "POST", f"{base}/EP-1/submit", PREPARER)
        await call(two_projects, "POST", f"{base}/EP-1/review", OWNER, json={"decision": "aprobar"})
        await verify(two_projects, project_id, "E2", items["2.2"], day=12)

        same_cutoff = await prepare(two_projects, project_id, cutoffDate="2027-12-11")
        second = await prepare(two_projects, project_id, cutoffDate="2027-12-15")
        open_one = await prepare(two_projects, project_id, cutoffDate="2027-12-20")

        assert same_cutoff.status_code == 400
        by_code = {line["edtCode"]: line for line in second.json()["lines"]}
        assert (by_code["2.1"]["previousAmount"], by_code["2.1"]["periodAmount"]) == (400, 0)
        assert (by_code["2.2"]["previousAmount"], by_code["2.2"]["periodAmount"]) == (0, 400)
        assert second.json()["totals"]["previousDirectCost"] == 400
        assert open_one.status_code == 409

    @pytest.mark.e2e
    async def test_partial_mode_pays_the_verified_percentage(self, two_projects):
        project_id, items = await imported_project(two_projects)
        switched = await call(two_projects, "PATCH", f"/projects/{project_id}", PREPARER, json={"paymentMode": "parcial"})
        await verify(two_projects, project_id, "E1", items["2.3"], day=10, progress_pct=50)

        statement = (await prepare(two_projects, project_id)).json()
        locked = await call(two_projects, "PATCH", f"/projects/{project_id}", PREPARER, json={"paymentMode": "hito"})

        assert switched.json()["paymentMode"] == "parcial"
        line = next(line for line in statement["lines"] if line["edtCode"] == "2.3")
        assert (line["verifiedPct"], line["accumulatedAmount"], line["pendingAmount"]) == (50, 200, 80)
        assert locked.status_code == 409

    @pytest.mark.e2e
    async def test_needs_a_budget_and_the_budget_permissions(self, two_projects):
        project_id, _ = await imported_project(two_projects)

        without_budget = await prepare(two_projects, "auditorium")
        not_allowed = await call(two_projects, "POST", f"/projects/{project_id}/payment-statements", WRITER, json={})
        cannot_read = await call(two_projects, "GET", f"/projects/{project_id}/payment-statements", VIEWER)
        await prepare(two_projects, project_id)
        await call(two_projects, "POST", f"/projects/{project_id}/payment-statements/EP-1/submit", PREPARER)
        preparer_cannot_approve = await call(
            two_projects,
            "POST",
            f"/projects/{project_id}/payment-statements/EP-1/review",
            plan_manager("write").model_copy(update={"permissions": {"budget": ["read", "write"]}}),
            json={"decision": "aprobar"},
        )

        assert (without_budget.status_code, "presupuesto" in without_budget.json()["error"]) == (409, True)
        assert not_allowed.status_code == 403
        assert cannot_read.status_code == 403
        assert preparer_cannot_approve.status_code == 403

    @pytest.mark.e2e
    async def test_only_a_draft_or_observed_statement_can_be_deleted(self, two_projects):
        project_id, _ = await imported_project(two_projects)
        base = f"/projects/{project_id}/payment-statements/EP-1"
        await prepare(two_projects, project_id)
        await call(two_projects, "POST", f"{base}/submit", PREPARER)

        submitted = await call(two_projects, "DELETE", base, PREPARER)
        await call(two_projects, "POST", f"{base}/review", OWNER, json={"decision": "observar", "observation": "Revisar"})
        observed = await call(two_projects, "DELETE", base, PREPARER)
        listed = await call(two_projects, "GET", f"/projects/{project_id}/payment-statements", PREPARER)

        assert (submitted.status_code, observed.status_code) == (409, 204)
        assert listed.json() == []
