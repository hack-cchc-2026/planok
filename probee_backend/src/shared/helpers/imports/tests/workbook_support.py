"""Planillas de prueba armadas en memoria, con la forma del presupuesto y la Gantt de un edificio."""

import io
from datetime import date, datetime

from openpyxl import Workbook

CUTOFF = date(2027, 12, 15)


def to_bytes(workbook: Workbook) -> bytes:
    buffer = io.BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


def build_budget_workbook(*, mismatched_item: bool = False, with_parameters: bool = True) -> bytes:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Presupuesto"
    sheet.append(["Edificio Mirador Los Aromos"])
    sheet.append(["Presupuesto en UF"])
    sheet.append([])
    sheet.append(["Ítem", "Descripción", "Unidad", "Cantidad", "P.U.", "Total"])
    sheet.append(["1", "OBRAS PRELIMINARES", None, None, None, 300])
    sheet.append(["1.1", "Instalación de faena", "gl", 1, 200, 200])
    sheet.append(["1.2", "Cierros provisorios", "ml", 50, 2, 100])
    sheet.append(["2", "OBRA GRUESA", None, None, None, 1200])
    sheet.append(["2.1", "Hormigones", None, None, None, None])
    sheet.append(["2.1.1", "Hormigón H30 losas", "m3", 100, 6, 600 if not mismatched_item else 650])
    sheet.append(["2.1.2", "Hormigón H30 muros", "m3", 50, 6, 300])
    sheet.append(["2.2", "Moldajes", "m2", 300, 1, 300])
    sheet.append(["3", "TERMINACIONES", None, None, None, 500])
    sheet.append(["3.1", "Tabiquería", "m2", 250, 2, 500])
    sheet.append([])
    sheet.append([None, "COSTO DIRECTO", None, None, None, 2000])
    sheet.append([None, "Gastos generales 13%", None, None, None, 260])
    sheet.append([None, "Utilidades 7%", None, None, None, 140])
    sheet.append([None, "IVA 19%", None, None, None, 456])
    if with_parameters:
        parameters = workbook.create_sheet("Parámetros")
        parameters.append(["Parámetro", "Valor"])
        parameters.append(["Valor UF", 39500.25])
        parameters.append(["Gastos generales", 0.13])
        parameters.append(["Utilidades", 0.07])
        parameters.append(["IVA", 0.19])
    return to_bytes(workbook)


def build_gantt_workbook(*, with_cutoff: bool = True) -> bytes:
    workbook = Workbook()
    other = workbook.active
    other.title = "Resumen"
    other.append(["Nada que ver aquí"])
    sheet = workbook.create_sheet("Programa")
    sheet.append(["Programa de obra"])
    if with_cutoff:
        sheet.append(["Fecha de corte", datetime(2027, 12, 15)])
    sheet.append([])
    sheet.append(["ID", "EDT", "Actividad", "Duración", "Predecesoras", "Inicio", "Fin", "% Plan corte", "% Real corte"])
    rows = [
        (1, "1", "Obras preliminares", 20, None, datetime(2027, 1, 4), datetime(2027, 1, 24), 1, 1),
        (2, "1.1", "Instalación de faena", 10, None, datetime(2027, 1, 4), datetime(2027, 1, 14), 1, 1),
        (3, "1.2", "Cierros provisorios", 10, "2", datetime(2027, 1, 14), datetime(2027, 1, 24), 1, 1),
        (4, "2", "Obra gruesa", 60, None, datetime(2027, 2, 1), datetime(2027, 4, 1), 1, 0.9),
        (5, "2.1", "Losa subterráneo", 20, "3", datetime(2027, 2, 1), datetime(2027, 2, 21), 1, 1),
        (6, "2.2", "Losa piso 1", 20, "5", datetime(2027, 2, 21), datetime(2027, 3, 13), 1, 1),
        (7, "2.3", "Losa piso 2", 20, "6", datetime(2027, 3, 13), datetime(2027, 4, 1), 1, 0.7),
        (8, "3", "Terminaciones", 30, None, datetime(2027, 11, 1), datetime(2027, 12, 31), 0.5, 0.2),
        (9, "3.1", "Tabiquería piso 1", 10, "7", datetime(2027, 11, 1), datetime(2027, 11, 11), 1, 0.5),
        (10, "3.2", "Tabiquería piso 2", 30, "9", datetime(2027, 11, 11), datetime(2027, 12, 31), 0.3, 0),
        (11, "4", "Hitos", 0, None, datetime(2027, 12, 31), datetime(2027, 12, 31), 0, 0),
        (12, "4.1", "Recepción municipal", 0, "10", datetime(2027, 12, 31), datetime(2027, 12, 31), 0, 0),
        (13, "5", "Aseo final", 5, "10", datetime(2027, 12, 26), datetime(2027, 12, 31), 0, 0),
    ]
    for row in rows:
        sheet.append(list(row))
    return to_bytes(workbook)


def build_unrelated_workbook() -> bytes:
    workbook = Workbook()
    workbook.active.append(["Nombre", "Teléfono"])
    workbook.active.append(["Ana", "+56 9 1234 5678"])
    return to_bytes(workbook)
