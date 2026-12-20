"""Ayudas de prueba: PDF con texto hechos desde los Excel del Mirador y un modelo simulado que los transcribe."""

import json
import re
from dataclasses import dataclass, field

from src.shared.helpers.imports.read_budget_workbook_helper import read_budget_workbook
from src.shared.helpers.imports.read_gantt_workbook_helper import read_gantt_workbook


def _escape(text: str) -> bytes:
    raw = text.encode("cp1252", errors="replace")
    return raw.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")


def build_text_pdf(pages: list[list[str]]) -> bytes:
    """PDF mínimo con capa de texto (Helvetica, A4 apaisado): una línea por elemento de cada página."""
    objects: list[bytes] = []
    page_ids = []
    font_id = 3
    objects_by_id: dict[int, bytes] = {font_id: b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"}
    next_id = 4
    for lines in pages:
        stream = b"BT /F1 8 Tf 30 560 Td 11 TL " + b" ".join(b"(" + _escape(line) + b") '" for line in lines) + b" ET"
        content_id, page_id = next_id, next_id + 1
        next_id += 2
        objects_by_id[content_id] = b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream"
        objects_by_id[page_id] = (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 842 595] /Resources << /Font << /F1 %d 0 R >> >> /Contents %d 0 R >>"
            % (font_id, content_id)
        )
        page_ids.append(page_id)
    objects_by_id[1] = b"<< /Type /Catalog /Pages 2 0 R >>"
    objects_by_id[2] = b"<< /Type /Pages /Kids [" + b" ".join(b"%d 0 R" % page for page in page_ids) + b"] /Count %d >>" % len(page_ids)

    output = bytearray(b"%PDF-1.4\n")
    offsets = {}
    for object_id in sorted(objects_by_id):
        offsets[object_id] = len(output)
        output += b"%d 0 obj\n" % object_id + objects_by_id[object_id] + b"\nendobj\n"
    xref = len(output)
    total = max(objects_by_id) + 1
    output += b"xref\n0 %d\n0000000000 65535 f \n" % total
    for object_id in range(1, total):
        output += b"%010d 00000 n \n" % offsets[object_id]
    output += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (total, xref)
    del objects
    return bytes(output)


def _number(value: float | None) -> str:
    """Formato chileno con los decimales que tenga el valor (hasta 4), como se ve en una planilla."""
    if value is None:
        return ""
    text = f"{value:,.4f}".rstrip("0").rstrip(".")
    return text.replace(",", "_").replace(".", ",").replace("_", ".")


def _cell(value: object) -> str:
    return "" if value is None else f"{value:g}" if isinstance(value, float) else str(value)


@dataclass
class TranscribablePdf:
    """Un PDF y lo que un modelo debería transcribir de cada página."""

    data: bytes
    replies: dict[int, dict] = field(default_factory=dict)


def budget_pdf(workbook: bytes, rows_per_page: int = 12) -> TranscribablePdf:
    budget = read_budget_workbook(workbook, "presupuesto.xlsx")
    rows: list[dict] = []
    for chapter in budget.chapters:
        rows.append({"code": chapter.code, "description": chapter.name, "unit": None, "quantity": None, "unitPrice": None, "total": chapter.direct_cost})
        rows.extend(
            {"code": item.code, "description": item.description, "unit": item.unit, "quantity": item.quantity, "unitPrice": item.unit_price, "total": item.total, "chapter": chapter.name}
            for item in budget.items
            if item.chapter_code == chapter.code
        )
    chunks = [rows[start:start + rows_per_page] for start in range(0, len(rows), rows_per_page)]
    pages, replies = [], {}
    for number, chunk in enumerate(chunks, start=1):
        lines = ["PRESUPUESTO ITEMIZADO - EDIFICIO MIRADOR LOS AROMOS", "Ítem   Descripción   Unidad   Cantidad   P.U. (UF)   Total (UF)"]
        lines += [f"{row['code']}   {row['description']}   {row['unit'] or ''}   {_number(row['quantity'])}   {_number(row['unitPrice'])}   {_number(row['total'])}" for row in chunk]
        reply: dict = {"rows": [{**row, "page": number} for row in chunk], "directCost": None, "parameters": None}
        if number == len(chunks):
            parameters = budget.parameters
            lines += [f"COSTO DIRECTO   {_number(budget.direct_cost)}", f"Valor UF   {_number(parameters.uf_value)}", f"Gastos generales {parameters.overhead_pct:g} %", f"Utilidades {parameters.profit_pct:g} %", f"IVA {parameters.vat_pct:g} %"]
            reply["directCost"] = {"page": number, "value": budget.direct_cost}
            reply["parameters"] = {"page": number, "currency": parameters.currency, "ufValue": parameters.uf_value, "overheadPct": parameters.overhead_pct, "profitPct": parameters.profit_pct, "vatPct": parameters.vat_pct}
        pages.append(lines)
        replies[number] = reply
    return TranscribablePdf(build_text_pdf(pages), replies)


def gantt_pdf(workbook: bytes, rows_per_page: int = 14) -> TranscribablePdf:
    gantt = read_gantt_workbook(workbook, "gantt.xlsx")
    rows = [
        {
            "id": activity.activity_id,
            "edt": activity.edt_code,
            "name": activity.name,
            "durationDays": activity.duration_days,
            "start": activity.start.isoformat() if activity.start else None,
            "end": activity.end.isoformat() if activity.end else None,
            "plannedPct": activity.planned_pct,
            "actualPct": activity.actual_pct,
            "predecessors": activity.predecessors,
        }
        for activity in gantt.activities
    ]
    chunks = [rows[start:start + rows_per_page] for start in range(0, len(rows), rows_per_page)]
    pages, replies = [], {}
    for number, chunk in enumerate(chunks, start=1):
        lines = ["CARTA GANTT - PROGRAMA DE OBRA", f"Fecha de corte: {gantt.cutoff_date:%d-%m-%Y}", "ID   EDT   Actividad   Duración   Inicio   Fin   % Plan corte   % Real corte   Predecesoras"]
        lines += [
            f"{_cell(row['id'])}   {row['edt']}   {row['name']}   {_cell(row['durationDays'])}   {_cell(row['start'])}   {_cell(row['end'])}   "
            f"{_cell(row['plannedPct'])}   {_cell(row['actualPct'])}   {_cell(row['predecessors'])}"
            for row in chunk
        ]
        pages.append(lines)
        replies[number] = {"activities": [{**row, "page": number} for row in chunk], "cutoffDate": {"page": number, "value": gantt.cutoff_date.isoformat()}}
    return TranscribablePdf(build_text_pdf(pages), replies)


class FakeTranscriber:
    """Modelo simulado: responde lo que hay en las páginas que recibe. Puede romper u omitir páginas."""

    def __init__(self, *documents: TranscribablePdf, broken_pages: set[int] | None = None, omitted_pages: set[int] | None = None):
        self.documents = documents
        self.broken_pages = broken_pages or set()
        self.omitted_pages = omitted_pages or set()
        self.calls: list[list[int]] = []
        self.kinds: list[str] = []

    async def converse(self, system, messages, tools, max_tokens):
        text = "\n".join(block.get("text", "") for block in messages[0]["content"])
        pages = [int(number) for number in re.findall(r"--- Página (\d+)", text)]
        self.calls.append(pages)
        usage = {"inputTokens": 1000, "outputTokens": 400}
        if self.broken_pages & set(pages):
            return {"message": {"content": [{"text": "No puedo leer estas páginas."}]}, "usage": usage}
        is_budget = "presupuesto" in system.split("\n")[0]
        self.kinds.append("presupuesto" if is_budget else "gantt")
        document = next(document for document in self.documents if ("rows" in next(iter(document.replies.values()))) == is_budget)
        merged: dict = {"rows": [], "directCost": None, "parameters": None} if is_budget else {"activities": [], "cutoffDate": None}
        for page in pages:
            if page in self.omitted_pages:
                continue
            reply = document.replies.get(page, {})
            for key, value in reply.items():
                if isinstance(value, list):
                    merged[key].extend(value)
                elif value is not None:
                    merged[key] = value
        return {"message": {"content": [{"text": "```json\n" + json.dumps(merged, ensure_ascii=False) + "\n```"}]}, "usage": usage}
