#!/usr/bin/env python3
"""Calendario y puntaje de un ciclo de 12 semanas. Solo biblioteca estándar.

Uso:
  python3 scripts/ciclo.py estado   [--hoy AAAA-MM-DD] [--dir ciclo]
  python3 scripts/ciclo.py puntaje  [--hoy AAAA-MM-DD] [--dir ciclo]

Archivos en la carpeta del ciclo (por defecto ./ciclo):
  ciclo.json    {"inicio": "AAAA-MM-DD", "acciones": [{"id": "B1", "nombre": "...", "dias": [0,1,2,3,4]}]}
                dias: 0 = lunes ... 6 = domingo
  checkins.csv  fecha,ids   (ids separados por espacio, uno por línea y día)
"""
import argparse
import csv
import json
import sys
from datetime import date, timedelta
from pathlib import Path

SEMANAS = 12


def semana_del_ciclo(inicio: date, hoy: date) -> int:
    """1..12 durante el ciclo, 13 en la semana de cierre, 0 antes, 14 después."""
    d = (hoy - inicio).days
    if d < 0:
        return 0
    return min(d // 7 + 1, SEMANAS + 2)


def ritual_de_hoy(inicio: date, hoy: date) -> list:
    s = semana_del_ciclo(inicio, hoy)
    if s == 0:
        return [f"El ciclo empieza en {(inicio - hoy).days} días."]
    if s > SEMANAS + 1:
        return ["Ciclo terminado: define el siguiente."]
    r = []
    if s == SEMANAS + 1:
        r.append("Semana 13: cierre del ciclo y definir el siguiente.")
    if hoy.weekday() == 6:
        r.append("Domingo: plan de la semana.")
    if hoy.weekday() == 2:
        r.append("Miércoles: checkpoint.")
    if s == 6 and hoy.weekday() == 2:
        r.append("Mitad del ciclo: compara el avance con la meta.")
    if s == SEMANAS and hoy.weekday() == 6:
        r.append("Última semana: prepara el cierre.")
    return r or ["Día de ejecución: haz lo planeado."]


def cargar(dir_: Path):
    cfg = json.loads((dir_ / "ciclo.json").read_text(encoding="utf-8"))
    inicio = date.fromisoformat(cfg["inicio"])
    chk = {}
    f = dir_ / "checkins.csv"
    if f.exists():
        with f.open(encoding="utf-8", newline="") as fh:
            for fila in csv.DictReader(fh):
                chk.setdefault(fila["fecha"], set()).update(fila["ids"].split())
    return cfg, inicio, chk


def puntaje_semana(cfg, inicio: date, chk, hoy: date) -> dict:
    s = semana_del_ciclo(inicio, hoy)
    if s < 1:
        return {"semana": s, "planeadas": 0, "hechas": 0, "porcentaje": None, "por_accion": {}}
    lunes = inicio + timedelta(days=(s - 1) * 7)
    por = {}
    plan = hecho = 0
    for a in cfg["acciones"]:
        p = h = 0
        for dia in a["dias"]:
            f = lunes + timedelta(days=dia)
            if f > hoy:
                continue
            p += 1
            if a["id"] in chk.get(f.isoformat(), set()):
                h += 1
        por[a["id"]] = {"planeadas": p, "hechas": h}
        plan += p
        hecho += h
    return {"semana": s, "planeadas": plan, "hechas": hecho,
            "porcentaje": round(100 * hecho / plan) if plan else None, "por_accion": por}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("orden", choices=["estado", "puntaje"])
    ap.add_argument("--hoy", default=date.today().isoformat())
    ap.add_argument("--dir", default="ciclo")
    a = ap.parse_args(argv)
    hoy = date.fromisoformat(a.hoy)
    cfg, inicio, chk = cargar(Path(a.dir))
    if a.orden == "estado":
        s = semana_del_ciclo(inicio, hoy)
        print(f"Semana {s} de {SEMANAS} (día {(hoy - inicio).days + 1})")
        for linea in ritual_de_hoy(inicio, hoy):
            print("-", linea)
    else:
        print(json.dumps(puntaje_semana(cfg, inicio, chk, hoy), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
