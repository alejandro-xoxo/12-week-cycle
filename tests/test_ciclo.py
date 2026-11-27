import json, sys, tempfile, unittest
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "armar-ciclo" / "scripts"))
import ciclo

INI = date(2026, 11, 23)  # lunes


def carpeta(d, inicio="2026-11-23", chk="fecha,ids\n"):
    d = Path(d)
    (d / "ciclo.json").write_text(json.dumps({"inicio": inicio,
        "acciones": [{"id": "B1", "nombre": "c", "dias": [0, 1, 2, 3, 4]},
                     {"id": "D1", "nombre": "t", "dias": [0, 1, 2]}]}))
    (d / "checkins.csv").write_text(chk)
    return d


class T(unittest.TestCase):
    def test_semanas(self):
        self.assertEqual(ciclo.semana_del_ciclo(INI, date(2026, 11, 22)), 0)
        self.assertEqual(ciclo.semana_del_ciclo(INI, date(2026, 11, 23)), 1)
        self.assertEqual(ciclo.semana_del_ciclo(INI, date(2026, 11, 30)), 2)
        self.assertEqual(ciclo.semana_del_ciclo(INI, date(2027, 2, 14)), 12)
        self.assertEqual(ciclo.semana_del_ciclo(INI, date(2027, 2, 15)), 13)
        self.assertEqual(ciclo.semana_del_ciclo(INI, date(2027, 2, 22)), 14)

    def test_rituales(self):
        self.assertIn("Domingo: plan de la semana.", ciclo.ritual_de_hoy(INI, date(2026, 11, 29)))
        self.assertIn("Miércoles: checkpoint.", ciclo.ritual_de_hoy(INI, date(2026, 11, 25)))
        self.assertTrue(any("Mitad" in x for x in ciclo.ritual_de_hoy(INI, date(2026, 12, 30))))
        self.assertTrue(any("Semana 13" in x for x in ciclo.ritual_de_hoy(INI, date(2027, 2, 17))))

    def test_sabado_sin_acciones(self):
        self.assertEqual(ciclo.ritual_de_hoy(INI, date(2026, 11, 28), {0, 1, 2, 3, 4}),
                         ["Hoy no hay acciones planeadas."])

    def test_puntaje_hoy_pendiente(self):
        with tempfile.TemporaryDirectory() as d:
            d = carpeta(d, chk="fecha,ids\n2026-11-23,B1 D1\n2026-11-24,B1\n2026-11-25,D1\n")
            cfg, ini, chk = ciclo.cargar(d)
            r = ciclo.puntaje_semana(cfg, ini, chk, date(2026, 11, 25))
            # B1 miércoles (hoy) sin marcar = pendiente, no fallo
            self.assertEqual((r["planeadas"], r["hechas"], r["porcentaje"]), (5, 4, 80))
            r2 = ciclo.puntaje_semana(cfg, ini, chk, date(2026, 11, 23))
            self.assertEqual((r2["planeadas"], r2["hechas"]), (2, 2))

    def test_minima_y_ids_sueltos(self):
        with tempfile.TemporaryDirectory() as d:
            d = carpeta(d, chk="fecha,ids\n2026-11-23,b1~,d1\n2026-11-24,B1,zz\n")
            cfg, ini, chk = ciclo.cargar(d)
            r = ciclo.puntaje_semana(cfg, ini, chk, date(2026, 11, 24))
            self.assertEqual(r["por_accion"]["B1"], {"planeadas": 2, "hechas": 1.5, "minimas": 1})

    def test_semana_dificil_y_fuera_del_ciclo(self):
        with tempfile.TemporaryDirectory() as d:
            d = carpeta(d)
            cfg, ini, chk = ciclo.cargar(d)
            r = ciclo.puntaje_semana(cfg, ini, chk, date(2026, 11, 26))
            self.assertEqual(r["porcentaje"], 0)
            self.assertIn("nota", r)
            self.assertIsNone(ciclo.puntaje_semana(cfg, ini, chk, date(2027, 2, 16))["porcentaje"])

    def test_errores_claros(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(SystemExit) as e:
                ciclo.cargar(Path(d))
            self.assertIn("No encuentro ciclo.json", str(e.exception))
            d2 = carpeta(Path(d) / "x") if (Path(d) / "x").mkdir() is None else None
            (d2 / "ciclo.json").write_text(json.dumps({"inicio": "2026-11-24", "acciones": []}))
            with self.assertRaises(SystemExit) as e2:
                ciclo.cargar(d2)
            self.assertIn("lunes", str(e2.exception))

    def test_dias_fuera_de_rango_y_json_malo(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "ciclo.json").write_text(json.dumps({"inicio": "2026-11-23",
                "acciones": [{"id": "A", "nombre": "x", "dias": [0, 9]}]}))
            with self.assertRaises(SystemExit) as e:
                ciclo.cargar(d)
            self.assertIn("fuera de 0 a 6", str(e.exception))
            (d / "ciclo.json").write_text(json.dumps({"inicio": "no-es-fecha", "acciones": []}))
            with self.assertRaises(SystemExit) as e2:
                ciclo.cargar(d)
            self.assertIn("inválido", str(e2.exception))


if __name__ == "__main__":
    unittest.main()
