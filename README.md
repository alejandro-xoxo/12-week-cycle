# ciclo-12-semanas

Una skill para armar un ciclo de 12 semanas desde cero y un asistente que lo supervisa. Está pensada para que otra persona la use sin banco de memoria: la skill la entrevista, escribe el ciclo y deja un contexto listo para su asistente personal.

## Qué hay
- `skills/armar-ciclo/`: la skill (`SKILL.md`), las plantillas y la referencia del método con sus fuentes.
- `skills/armar-ciclo/scripts/ciclo.py`: calcula en qué semana vas, qué ritual toca hoy y el cumplimiento de la semana. Solo Python estándar. Va dentro de la skill para que viaje con ella al instalarla.
- `tests/`: pruebas del script.

## Cómo se usa
1. Añade `skills/armar-ciclo/` a tu agente (por ejemplo, cópiala a la carpeta de skills de Claude Code o Codex) y pídele «armar mi ciclo».
2. Responde la entrevista. Al terminar tendrás `ciclo/ciclo.json`, `ciclo/CICLO.md`, `ciclo/CONTEXTO-ASISTENTE.md` y `ciclo/checkins.csv`.
3. Pega `CONTEXTO-ASISTENTE.md` en tu asistente personal. Desde ahí él corre `ciclo.py estado` cada día y `puntaje` cada miércoles.
4. Al terminar la semana 12, vuelve al paso 1 para el ciclo siguiente.

## Prueba
```bash
python3 -I -m unittest discover -s tests
```

## Estado
Primer borrador. No probado con una persona real todavía.
