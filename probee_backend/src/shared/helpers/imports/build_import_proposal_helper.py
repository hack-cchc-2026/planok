"""Cruza la ficha, el presupuesto y la Gantt en una propuesta de proyecto y partidas (sin guardar nada)."""

from dataclasses import dataclass, field

from src.shared.enums.work_item_kind_enum import WorkItemKind
from src.shared.helpers.imports.allocate_largest_remainder_helper import allocate_largest_remainder
from src.shared.helpers.imports.calculate_activity_weights_helper import calculate_activity_weights
from src.shared.helpers.imports.normalize_text_helper import normalize_text
from src.shared.schemas.import_proposal_schemas import (
    ProposalBudgetSchema,
    ProposalChapterSchema,
    ProposalProjectSchema,
    ProposalWarningSchema,
    ProposalWorkItemSchema,
)
from src.shared.schemas.import_read_schemas import BudgetReadSchema, GanttReadSchema
from src.shared.schemas.project_sheet_schema import ProjectSheetSchema

ORIGIN_BUDGET = "presupuesto"
ORIGIN_GANTT = "gantt"
ORIGIN_SHEET = "ficha"
ORIGIN_PROPOSAL = "propuesta"


@dataclass
class ImportProposalParts:
    project: ProposalProjectSchema
    sources: dict[str, str]
    budget: ProposalBudgetSchema | None
    work_items: list[ProposalWorkItemSchema]
    warnings: list[ProposalWarningSchema] = field(default_factory=list)
    model_fields: list[str] = field(default_factory=list)


def _sheet_fields(sheet: ProjectSheetSchema | None, label: str | None) -> tuple[dict, dict[str, str]]:
    if sheet is None:
        return {}, {}
    values = {key: value for key, value in sheet.model_dump().items() if value is not None}
    return values, {key: label or "ficha" for key in values}


def _map_chapters(budget: BudgetReadSchema | None, gantt: GanttReadSchema) -> dict[str, str]:
    """Capítulo de la Gantt (primer nivel de la EDT) → capítulo del presupuesto (por código o por nombre)."""
    if budget is None:
        return {}
    budget_codes = {chapter.code for chapter in budget.chapters}
    budget_by_name = {normalize_text(chapter.name): chapter.code for chapter in budget.chapters}
    gantt_chapter_names = {
        activity.chapter_code: activity.name
        for activity in gantt.activities
        if activity.is_summary and "." not in activity.edt_code
    }

    mapping = {}
    for code in {activity.chapter_code for activity in gantt.activities}:
        if code in budget_codes:
            mapping[code] = code
        elif (name := normalize_text(gantt_chapter_names.get(code, ""))) in budget_by_name:
            mapping[code] = budget_by_name[name]
    return mapping


def build_import_proposal(
    sheet: ProjectSheetSchema | None,
    budget: BudgetReadSchema | None,
    gantt: GanttReadSchema | None,
    sheet_label: str | None = None,
) -> ImportProposalParts:
    warnings: list[ProposalWarningSchema] = []
    if budget:
        warnings.extend(ProposalWarningSchema(origin=ORIGIN_BUDGET, message=text) for text in budget.warnings)
    if gantt:
        warnings.extend(ProposalWarningSchema(origin=ORIGIN_GANTT, message=text) for text in gantt.warnings)

    values, sources = _sheet_fields(sheet, sheet_label)
    # La ficha siempre la lee el modelo; el presupuesto y la Gantt solo cuando vienen en PDF.
    model_keys = set(values)
    if budget:
        parameters = budget.parameters
        for key in ("currency", "uf_value", "overhead_pct", "profit_pct", "vat_pct"):
            value = getattr(parameters, key)
            if value is not None and key not in values:
                values[key] = value
                sources[key] = parameters.source or f"Presupuesto · hoja {budget.sheet_name}"
                if budget.read_by_model:
                    model_keys.add(key)
    gantt_label = None
    if gantt:
        gantt_label = f"{gantt.filename or 'Gantt'} · modelo" if gantt.read_by_model else f"{gantt.filename or 'Gantt'} · hoja {gantt.sheet_name}"
    if gantt and gantt.cutoff_date:
        values["cutoff_date"] = gantt.cutoff_date
        sources["cutoff_date"] = gantt_label
        if gantt.read_by_model:
            model_keys.add("cutoff_date")
    if gantt and "start_date" not in values:
        starts = [activity.start for activity in gantt.activities if activity.start]
        ends = [activity.end for activity in gantt.activities if activity.end]
        if starts and ends:
            values["start_date"], values["end_date"] = min(starts), max(ends)
            sources["start_date"] = sources["end_date"] = gantt_label
            if gantt.read_by_model:
                model_keys.update(("start_date", "end_date"))
    values.setdefault("currency", "UF")

    project = ProposalProjectSchema.model_validate(values)
    camel_sources = {_camel(key): source for key, source in sources.items()}
    model_fields = sorted(_camel(key) for key in model_keys)

    if gantt is None:
        warnings.append(ProposalWarningSchema(origin=ORIGIN_PROPOSAL, message="Falta la Gantt: sin ella no hay partidas que proponer."))
        return ImportProposalParts(project, camel_sources, _budget_summary(budget, {}), [], warnings, model_fields)

    chapter_map = _map_chapters(budget, gantt)
    budget_chapters = {chapter.code: chapter for chapter in budget.chapters} if budget else {}
    gantt_chapter_names = {
        activity.chapter_code: activity.name
        for activity in gantt.activities
        if activity.is_summary and "." not in activity.edt_code
    }

    rows = []
    for activity in gantt.activities:
        if activity.is_summary:
            continue
        planned_date = activity.end or activity.start
        if planned_date is None:
            warnings.append(ProposalWarningSchema(
                origin=ORIGIN_GANTT,
                message=f"Actividad {activity.edt_code} «{activity.name}» se omite: no tiene fechas.",
            ))
            continue
        budget_code = chapter_map.get(activity.chapter_code)
        is_milestone = activity.duration_days <= 0
        kind = WorkItemKind.CONTROL if is_milestone or (budget is not None and budget_code is None) else WorkItemKind.PAYMENT
        chapter_name = (
            budget_chapters[budget_code].name if budget_code in budget_chapters
            else gantt_chapter_names.get(activity.chapter_code)
        )
        rows.append((activity, planned_date, budget_code, kind, chapter_name))

    if budget is not None:
        weights = calculate_activity_weights(
            [(code if kind == WorkItemKind.PAYMENT else None, activity.duration_days) for activity, _, code, kind, _ in rows],
            {code: chapter.direct_cost for code, chapter in budget_chapters.items()},
        )
    else:
        warnings.append(ProposalWarningSchema(
            origin=ORIGIN_PROPOSAL,
            message="Falta el presupuesto: los pesos se reparten solo por duración de las actividades.",
        ))
        weights = allocate_largest_remainder(
            [activity.duration_days if kind == WorkItemKind.PAYMENT else 0.0 for activity, _, _, kind, _ in rows]
        )

    unmatched = sorted({activity.chapter_code for activity, _, code, kind, _ in rows if budget is not None and code is None and activity.duration_days > 0})
    for code in unmatched:
        name = gantt_chapter_names.get(code)
        label = f"El capítulo {code} «{name}»" if name else f"El capítulo {code}"
        warnings.append(ProposalWarningSchema(
            origin=ORIGIN_PROPOSAL,
            message=f"{label} de la Gantt no está en el presupuesto: sus actividades quedan de control (peso 0).",
        ))

    payment_counts: dict[str, int] = {}
    for _, _, code, kind, _ in rows:
        if kind == WorkItemKind.PAYMENT and code is not None:
            payment_counts[code] = payment_counts.get(code, 0) + 1
    for code, chapter in budget_chapters.items():
        if chapter.direct_cost > 0 and payment_counts.get(code, 0) == 0:
            warnings.append(ProposalWarningSchema(
                origin=ORIGIN_PROPOSAL,
                message=f"El capítulo {code} «{chapter.name}» del presupuesto no tiene actividades en la Gantt: su costo no se reparte.",
            ))

    work_items = [
        ProposalWorkItemSchema(
            id=f"P{index:03d}",
            name=activity.name[:200],
            edt_code=activity.edt_code,
            chapter=chapter_name[:200] if chapter_name else None,
            level=activity.level,
            planned_start=activity.start,
            planned_date=planned_date,
            weight_bp=weight if kind == WorkItemKind.PAYMENT else 0,
            kind=kind,
            declared_pct=activity.actual_pct if activity.actual_pct is None or 0 <= activity.actual_pct <= 100 else None,
            planned_pct=activity.planned_pct,
            source=activity.source[:200],
            read_by_model=gantt.read_by_model,
            page=activity.page,
        )
        for index, ((activity, planned_date, _, kind, chapter_name), weight) in enumerate(zip(rows, weights, strict=True), start=1)
    ]

    return ImportProposalParts(project, camel_sources, _budget_summary(budget, payment_counts), work_items, warnings, model_fields)


def _camel(key: str) -> str:
    return ProposalProjectSchema.model_fields[key].alias or key


def _budget_summary(budget: BudgetReadSchema | None, payment_counts: dict[str, int]) -> ProposalBudgetSchema | None:
    if budget is None:
        return None
    return ProposalBudgetSchema(
        sheet_name=budget.sheet_name,
        direct_cost=budget.direct_cost,
        item_count=len(budget.items),
        read_by_model=budget.read_by_model,
        chapters=[
            ProposalChapterSchema(
                code=chapter.code,
                name=chapter.name,
                direct_cost=chapter.direct_cost,
                payment_item_count=payment_counts.get(chapter.code, 0),
                source=chapter.source,
                read_by_model=budget.read_by_model,
                page=chapter.page,
            )
            for chapter in budget.chapters
        ],
    )
