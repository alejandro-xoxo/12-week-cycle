import json, sys, tempfile, unittest
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "armar-ciclo" / "scripts"))
import ciclo

INI = date(2026, 11, 23)  # lunes


class T(unittest.TestCase):
    def test_semanas(self):
        self.assertEqual(ciclo.semana_del_ciclo(INI, date(2026, 11, 22)), 0)
        self.assertEqual(ciclo.semana_del_ciclo(INI, date(2026, 11, 23)), 1)
        self.assertEqual(ciclo.semana_del_ciclo(INI, date(2026, 11, 29)), 1)
        self.assertEqual(ciclo.semana_del_ciclo(INI, date(2026, 11, 30)), 2)
        self.assertEqual(ciclo.semana_del_ciclo(INI, date(2027, 2, 14)), 12)
        self.assertEqual(ciclo.semana_del_ciclo(INI, date(2027, 2, 15)), 13)
        self.assertEqual(ciclo.semana_del_ciclo(INI, date(2027, 2, 22)), 14)

    def test_rituales(self):
        self.assertIn("Domingo: plan de la semana.", ciclo.ritual_de_hoy(INI, date(2026, 11, 29)))
        self.assertIn("Miércoles: checkpoint.", ciclo.ritual_de_hoy(INI, date(2026, 11, 25)))
        self.assertTrue(any("Mitad" in x for x in ciclo.ritual_de_hoy(INI, date(2026, 12, 30))))
        self.assertTrue(any("Semana 13" in x for x in ciclo.ritual_de_hoy(INI, date(2027, 2, 17))))

    def test_puntaje(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "ciclo.json").write_text(json.dumps({"inicio": "2026-11-23",
                "acciones": [{"id": "B1", "nombre": "c", "dias": [0, 1, 2, 3, 4]},
                             {"id": "D1", "nombre": "t", "dias": [0, 1, 2]}]}))
            (d / "checkins.csv").write_text("fecha,ids\n2026-11-23,B1 D1\n2026-11-24,B1\n2026-11-25,D1\n")
            cfg, ini, chk = ciclo.cargar(d)
            r = ciclo.puntaje_semana(cfg, ini, chk, date(2026, 11, 25))
            self.assertEqual((r["planeadas"], r["hechas"], r["porcentaje"]), (6, 4, 67))
            # los días futuros no cuentan como fallo
            r2 = ciclo.puntaje_semana(cfg, ini, chk, date(2026, 11, 23))
            self.assertEqual((r2["planeadas"], r2["hechas"]), (2, 2))


if __name__ == "__main__":
    unittest.main()
