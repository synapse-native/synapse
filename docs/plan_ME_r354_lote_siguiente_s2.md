# Plan ME r354 — Lote S1→S2: bajar baseline del ratchet (152→149)

## Objetivo

Migrar un lote pequeño y verificable de tests del harness S1 al compilador
canónico S2, reduciendo la deuda congelada del ratchet H-PARIDAD-S1-S2. El lote
se elige entre tests que S2 compila con `-o` sin modificar aserciones de
comportamiento (probado antes de codificar con probes reales sobre
`dist/bin/synapse.exe`).

Baseline antes: 152. Baseline después: 149 (3 archivos migrados).

## Lote (3 archivos)

| Archivo | Puerta S1 | Migración |
|---|---|---|
| `tests/unit/test_ast_abi.py` | `main.py` | `python main.py <drv>` → `compilador_canonico <drv> -o <exe>` |
| `tests/integration/test_update_nativo.py` | `main.py` | `python main.py <fixture> -o <exe>` → `compilador_canonico <fixture> -o <exe>` |
| `tests/integration/test_string_utils.py` | `main.py` | `python main.py <ruta>` → `compilador_canonico <ruta> -o <exe>` |

Ajustes de soporte (misma mecánica aprobada en r344):
`auditoria/harness_s1_baseline.txt` se regenera en 149 y
`tests/auditoria/test_r343_ratchet_puertas_s1.py` actualiza la expectativa del
repositorio congelado (`152` → `149`).

Fuera de alcance y registrado como hallazgo: `tests/unit/test_puente_ffi_lista_mapa.py`
no es migrable hoy — S2 falla al compilar el driver con conflicto de tipos FFI
(`_syn_mapa_claves`/`_syn_mapa_valores`: `void*` vs `int64_t`). Queda como
`H-R354-1` con resolución asignada.

## Requisitos

requisito: Manual 1 §3.1
texto: "El compilador unificado procesa código fuente de Synapse (.syn), Syquex (.syq) e incluso prompts en lenguaje natural (via OpenSyn) a través de un pipeline compartido:"
implementacion: Los 3 tests migrados dejan de invocar `main.py` (S1) y usan el binario canónico S2 vía `compilador_canonico`/`resolver_compilador_canonico` con `-o`; `auditoria/harness_s1_baseline.txt` se regenera en 149 y `tests/auditoria/test_r343_ratchet_puertas_s1.py` fija la nueva expectativa.
oraculo: auditoria/oraculos/oraculo_r354_lote_siguiente_s2.py

requisito: Manual 9 §6.2
texto: "La suite de tests completa en cada target."
implementacion: El ratchet `auditoria/verificar_harness_s2.py` sigue en 0 altas con baseline 149; el oráculo ejecuta el gate y comprueba que los 3 archivos migrados ya no contienen puertas S1; la aprobación del Arquitecto queda registrada en `docs/gobernancia/aprobaciones_tests.json`.
oraculo: auditoria/oraculos/oraculo_r354_lote_siguiente_s2.py

## Riesgos

- Modificar tests existentes requiere aprobación explícita del Arquitecto en
  `docs/gobernancia/aprobaciones_tests.json` (gate `verificar_agentes.py`).
- Compilaciones S2 son más lentas que `ejecutar_compilador` in-process; el
  oráculo solo corre el ratchet (barato) y el test completo se mide aparte.
- `test_puente_ffi_lista_mapa.py` queda fuera; el hallazgo H-R354-1 evita
  declarar migrada una puerta que S2 todavía no soporta.

## Criterio de cierre

- Los 3 tests migrados pasan con S2.
- `python auditoria/verificar_harness_s2.py` reporta baseline 149, 0 altas.
- `python auditoria/contrastar.py --plan docs/plan_ME_r354_lote_siguiente_s2.md` PASS.
- `python auditoria/verificar_alineacion.py` 0 brechas.
- Aprobación del Arquitecto registrada para los tests modificados.
