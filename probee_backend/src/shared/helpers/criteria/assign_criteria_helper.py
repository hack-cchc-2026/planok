"""Asigna los criterios propuestos a las partidas existentes del mismo piso, por disciplina y nombre.

No crea partidas ni cambia pesos: un criterio solo se agrega a partidas de pago que ya existen.
"""

import re
from collections.abc import Iterable
from typing import Protocol

from src.shared.enums.work_item_kind_enum import WorkItemKind
from src.shared.helpers.criteria.criterion_draft import CriteriaTarget, CriterionDraft
from src.shared.helpers.imports.normalize_text_helper import normalize_text

# Palabras que buscan la partida, en orden: primero en el nombre, después en el capítulo.
TARGET_KEYWORDS: dict[CriteriaTarget, tuple[str, ...]] = {
    CriteriaTarget.ELECTRICAL_INSTALLATIONS: ("instalaciones embutidas", "instalaciones electricas", "electrica"),
    CriteriaTarget.PLUMBING_INSTALLATIONS: ("instalaciones embutidas", "instalaciones sanitarias", "sanitaria"),
    CriteriaTarget.FIXTURES: ("artefactos", "instalaciones sanitarias", "instalaciones embutidas"),
    CriteriaTarget.WALLS: ("muros", "obra gruesa"),
    CriteriaTarget.SLABS: ("losa", "obra gruesa"),
    CriteriaTarget.STRUCTURE: ("obra gruesa", "muros", "losa"),
    CriteriaTarget.FLOORS: ("pisos", "pavimento"),
}


class WorkItemLike(Protocol):
    id: str
    name: str
    chapter: str | None
    level: int | None
    kind: str
    criteria: list


def criterion_key(text: str) -> str:
    """Para comparar criterios sin importar mayúsculas, tildes ni signos."""
    return normalize_text(text)


def _has(keyword: str, text: str | None) -> bool:
    return re.search(rf"\b{re.escape(keyword)}", normalize_text(text)) is not None


def find_target_items(target: CriteriaTarget, items: list[WorkItemLike]) -> list[WorkItemLike]:
    keywords = TARGET_KEYWORDS[target]
    for field in ("name", "chapter"):
        for keyword in keywords:
            found = [item for item in items if _has(keyword, getattr(item, field))]
            if found:
                return found
    return []


def draft_levels(draft: CriterionDraft, levels: list[int]) -> list[int | None]:
    """Pisos donde aplica: el del criterio si está entre los de la lámina; si no, todos los de la lámina."""
    if draft.level is not None:
        return [draft.level] if not levels or draft.level in levels else []
    return list(levels) or [None]


def assign_criteria(
    drafts: Iterable[CriterionDraft],
    work_items: list[WorkItemLike],
    levels: list[int],
) -> list[tuple[WorkItemLike, CriterionDraft]]:
    """Pares (partida, criterio) para los pisos dados. Las del modelo ya traen su partida."""
    payable = [item for item in work_items if item.kind == WorkItemKind.PAYMENT.value]
    by_id = {item.id: item for item in payable}
    pairs: list[tuple[WorkItemLike, CriterionDraft]] = []
    for draft in drafts:
        if draft.work_item_id is not None:
            item = by_id.get(draft.work_item_id)
            if item is not None and (not levels or item.level in levels):
                pairs.append((item, draft))
            continue
        if draft.target is None:
            continue
        for level in draft_levels(draft, levels):
            on_level = [item for item in payable if item.level == level]
            pairs.extend((item, draft) for item in find_target_items(draft.target, on_level))
    return pairs


def drop_repeated(
    pairs: list[tuple[WorkItemLike, CriterionDraft]],
    taken: set[tuple[str, str]],
) -> tuple[list[tuple[WorkItemLike, CriterionDraft]], int]:
    """Quita los criterios que la partida ya tiene, que ya se propusieron o que se repiten. Devuelve cuántos quitó."""
    seen = set(taken)
    for item, _ in pairs:
        seen.update((item.id, criterion_key(text)) for text in item.criteria)
    kept = []
    for item, draft in pairs:
        key = (item.id, criterion_key(draft.text))
        if key in seen:
            continue
        seen.add(key)
        kept.append((item, draft))
    return kept, len(pairs) - len(kept)
