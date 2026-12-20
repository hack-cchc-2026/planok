"""Estados de pago: preparar desde el presupuesto y el avance verificado, enviar, observar y aprobar.

Permisos de la organización (módulo budget): quien prepara tiene read y write; el mandante, read y approve."""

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
        # Sin ficha no hay dirección: se escribe, como en el portal, para ubicar la obra y poder activarla.
        json={"project": {**proposal["project"], "address": "Av. Apoquindo 3000, Las Condes"}, "workItems": proposal["workItems"]},
    )
    await call(factory, "PATCH", f"/projects/{project_id}", APPROVER, json={"status": "activo"})
    overview = (await call(factory, "GET", f"/projects/{project_id}")).json()
    return project_id, {item["edtCode"]: item["id"] for item in overview["workItems"]}


async def verify(
    factory, project_id: str, evidence_id: str, work_item_id: str, day: int, progress_pct=None, status="verificada"
):
    """Evidencia que cumple, ya verificada por el revisor en diciembre de 2027 (o pendiente, si se indica)."""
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
                status=status,
                registered_at=reviewed_at,
                reviewed_by="Roberto" if status == "verificada" else None,
                reviewed_at=reviewed_at if status == "verificada" else None,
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


def path(project_id: str, number: int, action: str = "") -> str:
    return f"/projects/{project_id}/payment-statements/{number}" + (f"/{action}" if action else "")


async def submit_and_approve(factory, project_id: str, number: int) -> None:
    await call(factory, "POST", path(project_id, number, "submit"), PREPARER)
    await call(factory, "POST", path(project_id, number, "approve"), OWNER)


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
        assert (statement["preparedBy"], statement["ufValue"]) == ("Dani", 39500.25)
        lines = statement["lines"]
        by_code = {line["edtCode"]: line for line in lines}
        assert [line["edtCode"] for line in lines] == ["1.1", "1.2", "2.1", "2.2", "2.3", "3.1", "3.2"]
        # Contratado = costo directo total (2.000 UF) × peso / 10.000.
        assert all(line["contractedAmount"] == round(2000 * line["weightBp"] / 10000, 2) for line in lines)
        line = by_code["2.1"]
        assert (line["verifiedPct"], line["periodAmount"]) == (100, line["contractedAmount"])
        assert line["evidenceIds"] == ["E1"]
        pending = by_code["2.3"]
        assert pending["pendingAmount"] == round(pending["contractedAmount"] * pending["declaredPct"] / 100, 2)
        totals = statement["totals"]
        period = line["contractedAmount"]
        assert (totals["contractedDirectCost"], totals["periodDirectCost"]) == (2000, period)
        assert totals["overhead"] == round(period * 0.13, 2)
        assert totals["net"] == round(period + totals["overhead"] + totals["profit"], 2)
        assert totals["totalToPay"] == round(totals["net"] + totals["vat"] - totals["retention"], 2)
        assert statement["totalsClp"]["totalToPay"] == round(totals["totalToPay"] * 39500.25)
        assert any("retención" in warning for warning in statement["warnings"])

    @pytest.mark.e2e
    async def test_goes_from_draft_to_submitted_observed_and_approved(self, two_projects):
        project_id, items = await imported_project(two_projects)
        await verify(two_projects, project_id, "E1", items["2.1"], day=10)
        await prepare(two_projects, project_id)

        cannot_approve_draft = await call(two_projects, "POST", path(project_id, 1, "approve"), OWNER)
        submitted = await call(two_projects, "POST", path(project_id, 1, "submit"), PREPARER)
        cannot_recalculate_submitted = await call(two_projects, "POST", path(project_id, 1, "recalculate"), PREPARER)
        no_comment = await call(two_projects, "POST", path(project_id, 1, "observe"), OWNER, json={"comment": ""})
        observed = await call(two_projects, "POST", path(project_id, 1, "observe"), OWNER, json={"comment": "Falta 2.2"})
        await verify(two_projects, project_id, "E2", items["2.2"], day=12)
        recalculated = await call(two_projects, "POST", path(project_id, 1, "recalculate"), PREPARER)
        await call(two_projects, "POST", path(project_id, 1, "submit"), PREPARER)
        approved = await call(two_projects, "POST", path(project_id, 1, "approve"), OWNER)
        locked = await call(two_projects, "POST", path(project_id, 1, "recalculate"), PREPARER)
        listed = await call(two_projects, "GET", f"/projects/{project_id}/payment-statements", OWNER)
        detail = await call(two_projects, "GET", path(project_id, 1), OWNER)

        assert cannot_approve_draft.status_code == 409
        assert (submitted.status_code, submitted.json()["status"], submitted.json()["submittedBy"]) == (200, "enviado", "Dani")
        assert cannot_recalculate_submitted.status_code == 409
        assert no_comment.status_code == 400
        assert (observed.json()["status"], observed.json()["reviewComment"]) == ("observado", "Falta 2.2")
        by_code = {line["edtCode"]: line for line in recalculated.json()["lines"]}
        assert recalculated.json()["totals"]["periodDirectCost"] == round(
            by_code["2.1"]["contractedAmount"] + by_code["2.2"]["contractedAmount"], 2
        )
        assert (approved.json()["status"], approved.json()["reviewedBy"], approved.json()["reviewComment"]) == (
            "aprobado",
            "Marta",
            None,
        )
        assert locked.status_code == 409
        assert [(item["number"], item["status"]) for item in listed.json()] == [(1, "aprobado")]
        assert (detail.json()["projectId"], detail.json()["status"]) == (project_id, "aprobado")

    @pytest.mark.e2e
    async def test_the_declared_progress_can_be_edited_only_in_a_draft(self, two_projects):
        project_id, items = await imported_project(two_projects)
        await prepare(two_projects, project_id)
        line_path = f"{path(project_id, 1)}/lines/{items['2.3']}"

        edited = await call(two_projects, "PATCH", line_path, PREPARER, json={"declaredPct": 40})
        out_of_range = await call(two_projects, "PATCH", line_path, PREPARER, json={"declaredPct": 120})
        recalculated = await call(two_projects, "POST", path(project_id, 1, "recalculate"), PREPARER)
        await call(two_projects, "POST", path(project_id, 1, "submit"), PREPARER)
        submitted = await call(two_projects, "PATCH", line_path, PREPARER, json={"declaredPct": 50})

        line = next(line for line in edited.json()["lines"] if line["edtCode"] == "2.3")
        assert (line["declaredPct"], line["pendingAmount"]) == (40, round(line["contractedAmount"] * 0.4, 2))
        assert out_of_range.status_code == 400
        kept = next(line for line in recalculated.json()["lines"] if line["edtCode"] == "2.3")
        assert kept["declaredPct"] == 40
        assert submitted.status_code == 409

    @pytest.mark.e2e
    async def test_numbers_are_correlative_and_previous_adds_up_the_approved_statements(self, two_projects):
        project_id, items = await imported_project(two_projects)
        await verify(two_projects, project_id, "E1", items["2.1"], day=10)
        await prepare(two_projects, project_id, cutoffDate="2027-12-11")
        await submit_and_approve(two_projects, project_id, 1)
        await verify(two_projects, project_id, "E2", items["2.2"], day=12)

        same_cutoff = await prepare(two_projects, project_id, cutoffDate="2027-12-11")
        second = await prepare(two_projects, project_id, cutoffDate="2027-12-13")
        open_one = await prepare(two_projects, project_id, cutoffDate="2027-12-20")
        await submit_and_approve(two_projects, project_id, 2)
        await verify(two_projects, project_id, "E3", items["3.1"], day=14)
        third = await prepare(two_projects, project_id, cutoffDate="2027-12-15")

        assert same_cutoff.status_code == 400
        assert open_one.status_code == 409
        assert [second.json()["number"], third.json()["number"]] == [2, 3]
        second_lines = {line["edtCode"]: line for line in second.json()["lines"]}
        assert (second_lines["2.1"]["previousAmount"], second_lines["2.1"]["periodAmount"]) == (
            second_lines["2.1"]["contractedAmount"],
            0,
        )
        assert second_lines["2.2"]["previousAmount"] == 0
        third_lines = {line["edtCode"]: line for line in third.json()["lines"]}
        paid_before = round(third_lines["2.1"]["contractedAmount"] + third_lines["2.2"]["contractedAmount"], 2)
        assert third.json()["totals"]["previousDirectCost"] == paid_before
        assert third.json()["totals"]["periodDirectCost"] == third_lines["3.1"]["contractedAmount"]

    @pytest.mark.e2e
    async def test_partial_mode_pays_the_percentage_set_when_reviewing(self, two_projects):
        project_id, items = await imported_project(two_projects)
        switched = await call(two_projects, "PATCH", f"/projects/{project_id}", PREPARER, json={"paymentMode": "parcial"})
        await verify(two_projects, project_id, "E1", items["2.3"], day=10, progress_pct=50)
        await verify(two_projects, project_id, "E2", items["2.1"], day=10)

        statement = (await prepare(two_projects, project_id)).json()
        locked = await call(two_projects, "PATCH", f"/projects/{project_id}", PREPARER, json={"paymentMode": "hito"})

        assert switched.json()["paymentMode"] == "parcial"
        by_code = {line["edtCode"]: line for line in statement["lines"]}
        half = by_code["2.3"]
        assert (half["verifiedPct"], half["accumulatedAmount"]) == (50, round(half["contractedAmount"] / 2, 2))
        assert by_code["2.1"]["verifiedPct"] == 100
        assert locked.status_code == 409

    @pytest.mark.e2e
    async def test_the_reviewer_can_set_the_progress_when_approving_in_partial_mode(self, two_projects):
        project_id, items = await imported_project(two_projects)
        await call(two_projects, "PATCH", f"/projects/{project_id}", PREPARER, json={"paymentMode": "parcial"})
        await verify(two_projects, project_id, "E1", items["2.3"], day=10, status="pendiente")

        reviewed = await call(
            two_projects,
            "PATCH",
            f"/projects/{project_id}/evidences/E1",
            principal_for("revisor", "Roberto"),
            json={"status": "verificada", "progressPct": 50},
        )
        statement = (await prepare(two_projects, project_id)).json()

        assert (reviewed.status_code, reviewed.json()["progressPct"]) == (200, 50)
        line = next(line for line in statement["lines"] if line["edtCode"] == "2.3")
        assert (line["verifiedPct"], line["evidenceIds"]) == (50, ["E1"])

    @pytest.mark.e2e
    async def test_needs_a_budget_and_the_budget_permissions(self, two_projects):
        project_id, _ = await imported_project(two_projects)

        without_budget = await prepare(two_projects, "auditorium")
        not_allowed = await call(two_projects, "POST", f"/projects/{project_id}/payment-statements", WRITER, json={})
        cannot_read = await call(two_projects, "GET", f"/projects/{project_id}/payment-statements", VIEWER)
        await prepare(two_projects, project_id)
        await call(two_projects, "POST", path(project_id, 1, "submit"), PREPARER)
        preparer_cannot_approve = await call(
            two_projects,
            "POST",
            path(project_id, 1, "approve"),
            plan_manager("write").model_copy(update={"permissions": {"budget": ["read", "write"]}}),
        )
        owner_cannot_prepare = await call(two_projects, "POST", path(project_id, 1, "submit"), OWNER)

        assert (without_budget.status_code, "presupuesto" in without_budget.json()["error"]) == (400, True)
        assert not_allowed.status_code == 403
        assert cannot_read.status_code == 403
        assert preparer_cannot_approve.status_code == 403
        assert owner_cannot_prepare.status_code == 403

    @pytest.mark.e2e
    async def test_an_archived_project_cannot_prepare_or_change_statements(self, two_projects):
        project_id, _ = await imported_project(two_projects)
        await prepare(two_projects, project_id)
        await call(two_projects, "PATCH", f"/projects/{project_id}", APPROVER, json={"status": "archivado"})

        created = await prepare(two_projects, project_id)
        submitted = await call(two_projects, "POST", path(project_id, 1, "submit"), PREPARER)
        listed = await call(two_projects, "GET", f"/projects/{project_id}/payment-statements", OWNER)

        assert (created.status_code, submitted.status_code) == (409, 409)
        assert listed.status_code == 200

    @pytest.mark.e2e
    async def test_amounts_are_hidden_without_budget_read(self, two_projects):
        project_id, _ = await imported_project(two_projects)

        auditor = await call(two_projects, "GET", f"/projects/{project_id}", principal_for("auditor"))
        owner = await call(two_projects, "GET", f"/projects/{project_id}", OWNER)

        assert auditor.json()["project"]["contract"]["ufValue"] is None
        assert auditor.json()["project"]["contract"]["vatPct"] == 19
        assert owner.json()["project"]["contract"]["ufValue"] == 39500.25
