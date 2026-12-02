# Verificación ME r360 — E2E de OpenSyn al compilador canónico S2

**Fecha:** 2026-12-02
**Alcance:** `tests/auditoria/test_oraculos_eof_cierre.py`,
`tests/auditoria/test_oraculos_eof_runtime.py`,
`tests/auditoria/test_eof_menu_bienvenida.py`,
`tests/auditoria/test_oraculos_config_ruta.py`,
`tests/auditoria/test_oraculos_opensyn_exe.py`,
`tests/auditoria/test_r343_ratchet_puertas_s1.py`
**Deuda:** H-PARIDAD-S1-S2 (ratchet 147→142)

## Cumplimiento

- Manual 1 §3.1 — "El compilador unificado procesa código fuente de Synapse (.syn), Syquex (.syq) e incluso prompts en lenguaje natural (via OpenSyn) a través de un pipeline compartido:": **CUMPLE**. Los 5 E2E de OpenSyn dejan de invocar `main.py` y compilan con `resolver_compilador_canonico()` (S2) más `-o`: `tests/auditoria/test_oraculos_eof_cierre.py:40`, `tests/auditoria/test_oraculos_eof_runtime.py:48`, `tests/auditoria/test_eof_menu_bienvenida.py:35`, `tests/auditoria/test_oraculos_config_ruta.py:46`, `tests/auditoria/test_oraculos_opensyn_exe.py:39`. El oráculo comprueba que no quedan puertas S1: `auditoria/oraculos/oraculo_r360_opensyn_e2e_s2.py:62`.
- Manual 9 §6.2 — "La suite de tests completa en cada target.": **CUMPLE**. El baseline del ratchet baja de 147 a 142 sin altas (`auditoria/harness_s1_baseline.txt`, 142 entradas); `tests/auditoria/test_r343_ratchet_puertas_s1.py:112` fija la expectativa y el oráculo ejecuta el gate y verifica la aprobación del Arquitecto (`auditoria/oraculos/oraculo_r360_opensyn_e2e_s2.py:44`, `auditoria/oraculos/oraculo_r360_opensyn_e2e_s2.py:78`).

Oráculo: `auditoria/oraculos/oraculo_r360_opensyn_e2e_s2.py`.

## Cambio

| Archivo | Antes | Después |
|---|---|---|
| `test_oraculos_eof_cierre.py` | `python main.py … -o` | `COMPILADOR + [PRINCIPAL, "-o", exe]` |
| `test_oraculos_eof_runtime.py` | `python main.py … -o` | `COMPILADOR + [PRINCIPAL, "-o", exe]` |
| `test_eof_menu_bienvenida.py` | `python main.py … -o` | `COMPILADOR + [PRINCIPAL, "-o", exe]` |
| `test_oraculos_config_ruta.py` | `python main.py … -o` (probe y OpenSyn) | `COMPILADOR + [ruta, "-o", exe]` |
| `test_oraculos_opensyn_exe.py` | `python main.py … -o` | `COMPILADOR + [PRINCIPAL, "-o", destino]` |

Se actualizaron docstrings/comentarios que citaban la puerta S1 y se eliminaron
imports/constantes ya innecesarios. Las aserciones de comportamiento no se
modificaron.

## Mediciones

| Chequeo | Resultado |
|---|---|
| `pytest` 5 E2E + `test_r343` | **24 passed, 1 skipped** (101,35 s) |
| `oraculo_r360_opensyn_e2e_s2.py` | PASS: ratchet 142/142, 5 E2E sin puertas S1, aprobación firmada, r343 en 142 |
| `verificar_harness_s2.py` | 142 tests con S1, 0 altas (`main.py=69`, `pipeline.py=42`, `compilar_texto=44`) |
| `contrastar.py --plan docs/plan_ME_r360_opensyn_e2e_s2.md` | PASS 2/2 |
| `verificar_alineacion.py` | 0 brechas |
| `alineacion.py --verificar --me r360_opensyn_e2e_s2` | OK (sin cambios de producción) |
| `verificar_agentes.py --validar-registro` | OK |
| `verificar_encoding.py --estricto` | OK (2.750 archivos, 0 defectos) |

## Nota de alcance

El único skip es `test_eof_menu_bienvenida.py`, condicional preexistente por la
instalación en `C:/Program Files/Synapse` (H-EOF-3): el menú de bienvenida no se
dispara en esta máquina. El mecanismo R2 sigue cubierto por el test estructural
de `test_oraculos_eof_cierre.py`. En máquina limpia/CI el fixture compila
OpenSyn con S2 y ejecuta el E2E.
