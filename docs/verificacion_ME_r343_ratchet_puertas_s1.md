# Verificación — ME r343_ratchet_puertas_s1

CUMPLE.

## Verificación

| requisito | verificación | resultado |
|---|---|---|
| Manual 1 §3.1 CUMPLE — pipeline compartido | `puertas_de()` detecta `import pipeline`/`from pipeline import` junto con `ejecutar_compilador`, `compilar_desde_texto` o `compilar_desde_syq`, y la invocación CLI de `pipeline.py` | 5 casos unitarios + 1 alta nueva rechazada |
| Manual 9 §6.2 CUMPLE — suite completa por target | `auditoria/verificar_harness_s2.py` congela 158 archivos y falla ante cualquier alta | OK 158, 0 altas |
| Manual 9 §6.2 CUMPLE — puertas visibles | JSON con `puertas`, `detalle` por archivo y conteo por puerta | `main.py=82, pipeline.py=45, compilar_texto=44` |

| check | resultado |
|---|---|
| `pytest tests/auditoria/test_r291b_harness_ratchet.py tests/auditoria/test_r343_ratchet_puertas_s1.py -q` | **13 passed** |
| `pytest tests/auditoria/test_r343_ratchet_puertas_s1.py -q` (oráculo) | **9 passed** |
| `verificar_harness_s2.py` | 158 congelados, sin altas |
| `contrastar.py --plan docs/plan_ME_r343_ratchet_puertas_s1.md` | PASS (2 requisitos) |
| `verificar_alineacion.py` | 0 brechas |
| `alineacion.py --verificar --me r343_ratchet_puertas_s1` | sin cambios de producción (auditoría/tests excluidos) |

## Alcance

H-R340-1 cerrado. El baseline 82 → 158 congela deuda existente, no la migra:
76 archivos usaban S1 por puertas que el ratchet no veía (35 por el módulo
`pipeline`, 42 por `compilar_texto`, 1 solo por CLI —`test_syquex_examples.py`—
y 2 por ambas). Los 8 tests que únicamente leen la fuente de `pipeline.py` para
inspeccionar flags no entran: no ejecutan S1. Migrarlos queda como deuda
registrada con el número real ya visible en el gate.
