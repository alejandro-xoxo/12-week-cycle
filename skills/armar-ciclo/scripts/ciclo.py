#!/usr/bin/env python3
"""Calendario y puntaje de un ciclo de 12 semanas. Solo biblioteca estándar.

Uso (ruta = donde esté este archivo):
  python3 -I <ruta>/ciclo.py estado   [--hoy AAAA-MM-DD] [--dir ciclo]
  python3 -I <ruta>/ciclo.py puntaje  [--hoy AAAA-MM-DD] [--dir ciclo]

Archivos en la carpeta del ciclo (por defecto ./ciclo):
  ciclo.json    {"inicio": "AAAA-MM-DD", "acciones": [{"id": "B1", "nombre": "...", "dias": [0,1,2,3,4]}]}
                inicio debe ser un lunes; dias: 0 = lunes ... 6 = domingo
  checkins.csv  fecha,ids   (ids separados por espacio o coma, mayúsculas o minúsculas).
                Un id con «~» al final (por ejemplo C1~) cuenta como versión mínima: medio punto.
"""
import argparse
import csv
import json
import sys
from datetime import date, timedelta
from pathlib import Path

SEMANAS = 12
BAJO = 40  # por debajo de este porcentaje, la semana se considera difícil


def semana_del_ciclo(inicio: date, hoy: date) -> int:
    """1..12 durante el ciclo, 13 en la semana de cierre, 0 antes, 14 después."""
    d = (hoy - inicio).days
    if d < 0:
        return 0
    return min(d // 7 + 1, SEMANAS + 2)


def ritual_de_hoy(inicio: date, hoy: date, dias_con_accion=None) -> list:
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
    if r:
        return r
    if dias_con_accion is not None and hoy.weekday() not in dias_con_accion:
        return ["Hoy no hay acciones planeadas."]
    return ["Día de ejecución: haz lo planeado."]


def _ids(texto: str):
    return {i.upper() for i in texto.replace(",", " ").split() if i}


def cargar(carpeta: Path):
    f = carpeta / "ciclo.json"
    if not f.exists():
        sys.exit(f"No encuentro ciclo.json en {carpeta}. Usa --dir con la carpeta del ciclo.")
    try:
        cfg = json.loads(f.read_text(encoding="utf-8"))
        inicio = date.fromisoformat(cfg["inicio"])
    except (ValueError, KeyError) as e:
        sys.exit(f"ciclo.json inválido: {e}")
    if inicio.weekday() != 0:
        sys.exit("ciclo.json: «inicio» debe ser un lunes.")
    conocidos = {a["id"].upper() for a in cfg["acciones"]}
    for a in cfg["acciones"]:
        if any(d not in range(7) for d in a["dias"]):
            sys.exit(f"ciclo.json: la acción {a['id']} tiene días fuera de 0 a 6.")
    chk = {}
    g = carpeta / "checkins.csv"
    if g.exists():
        with g.open(encoding="utf-8", newline="") as fh:
            for fila in csv.DictReader(fh):
                ids = _ids(fila["ids"])
                for i in ids:
                    if i.rstrip("~") not in conocidos:
                        print(f"Aviso: id desconocido «{i}» en {fila['fecha']}", file=sys.stderr)
                chk.setdefault(fila["fecha"], set()).update(ids)
    return cfg, inicio, chk


def puntaje_semana(cfg, inicio: date, chk, hoy: date) -> dict:
    s = semana_del_ciclo(inicio, hoy)
    if s < 1 or s > SEMANAS:
        return {"semana": s, "planeadas": 0, "hechas": 0, "porcentaje": None, "por_accion": {}}
    lunes = inicio + timedelta(days=(s - 1) * 7)
    por = {}
    plan = hecho = 0.0
    for a in cfg["acciones"]:
        aid = a["id"].upper()
        p = h = 0.0
        minimas = 0
        for dia in a["dias"]:
            f = lunes + timedelta(days=dia)
            marcas = chk.get(f.isoformat(), set())
            if f > hoy:
                continue
            if f == hoy and aid not in marcas and aid + "~" not in marcas:
                continue  # hoy sin check-in todavía: pendiente, no fallo
            p += 1
            if aid in marcas:
                h += 1
            elif aid + "~" in marcas:
                h += 0.5
                minimas += 1
        por[a["id"]] = {"planeadas": int(p), "hechas": h, "minimas": minimas}
        plan += p
        hecho += h
    pct = round(100 * hecho / plan) if plan else None
    out = {"semana": s, "planeadas": int(plan), "hechas": hecho, "porcentaje": pct, "por_accion": por}
    if pct is not None and pct < BAJO:
        out["nota"] = "semana difícil: reduce acciones, no la meta"
    return out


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
        if s == 0:
            pass
        elif s > SEMANAS + 1:
            pass
        elif s == SEMANAS + 1:
            print(f"Semana 13 (cierre), día {(hoy - inicio).days + 1}")
        else:
            print(f"Semana {s} de {SEMANAS} (día {(hoy - inicio).days + 1})")
        dias = {d for x in cfg["acciones"] for d in x["dias"]}
        for linea in ritual_de_hoy(inicio, hoy, dias):
            print("-", linea)
    else:
        print(json.dumps(puntaje_semana(cfg, inicio, chk, hoy), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
