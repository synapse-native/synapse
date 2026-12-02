# Plan ME r360 — E2E de OpenSyn al compilador canónico S2 (147→142)

## Objetivo

Migrar los 5 E2E de OpenSyn que aún compilaban con `main.py` (S1) al compilador
canónico S2, ahora que H-R358-2 está cerrado y S2 compila
`opensyn/principal.syn` completo. El lote se validó con probes reales sobre
`dist/bin/synapse.exe` antes de editar: OpenSyn y el probe de config compilan
con `-o`, y el binario de OpenSyn cierra el chat por EOF con rc=0.

Baseline antes: 147. Baseline después: 142 (5 archivos migrados).

## Lote (5 archivos)

| Archivo | Puerta S1 | Migración |
|---|---|---|
| `tests/auditoria/test_oraculos_eof_cierre.py` | `main.py` | fixture → `resolver_compilador_canonico() + [PRINCIPAL, "-o", exe]` |
| `tests/auditoria/test_oraculos_eof_runtime.py` | `main.py` | fixture → compilador canónico S2 con `-o` |
| `tests/auditoria/test_eof_menu_bienvenida.py` | `main.py` | fixture → compilador canónico S2 con `-o` |
| `tests/auditoria/test_oraculos_config_ruta.py` | `main.py` | probes (config y OpenSyn) → compilador canónico S2 con `-o` |
| `tests/auditoria/test_oraculos_opensyn_exe.py` | `main.py` | `_build()` → compilador canónico S2 con `-o` |

Ajustes de soporte: se eliminan las menciones textuales a la puerta S1 en
docstrings/comentarios, `auditoria/harness_s1_baseline.txt` se regenera en 142 y
`tests/auditoria/test_r343_ratchet_puertas_s1.py` fija la nueva expectativa
(147→142). Las aserciones de comportamiento no se modifican.

## Requisitos

requisito: Manual 1 §3.1
texto: "El compilador unificado procesa código fuente de Synapse (.syn), Syquex (.syq) e incluso prompts en lenguaje natural (via OpenSyn) a través de un pipeline compartido:"
implementacion: los 5 E2E de OpenSyn dejan de invocar `main.py` (S1) y compilan con el binario canónico S2 vía `resolver_compilador_canonico()` con `-o`; el ratchet se regenera en 142 y `test_r343` fija la nueva expectativa.
oraculo: auditoria/oraculos/oraculo_r360_opensyn_e2e_s2.py

requisito: Manual 9 §6.2
texto: "La suite de tests completa en cada target."
implementacion: `verificar_harness_s2.py` queda en 0 altas con baseline 142; el oráculo ejecuta el gate, verifica que los 5 archivos no contienen puertas S1, valida la aprobación del Arquitecto y la expectativa de `test_r343`; los E2E se ejecutan con S2.
oraculo: auditoria/oraculos/oraculo_r360_opensyn_e2e_s2.py

## Riesgos

- Modificar tests existentes requiere aprobación explícita del Arquitecto en
  `docs/gobernancia/aprobaciones_tests.json` (gate `verificar_agentes.py`).
- Los E2E de OpenSyn compilan un binario grande; se mantiene el timeout de 900 s
  del fixture y se mide el lote completo aparte.
- `test_oraculos_opensyn_exe.py` valida frescura de `dist/bin/opensyn.exe`; si el
  artefacto es anterior al último commit de `opensyn/principal.syn`, el test debe
  regenerarlo conforme a su contrato, no maquillarse.
- `test_oraculos_eof_runtime.py` ejecuta como regresión el oráculo R155; al
  migrar ese oráculo, la regresión también pasa a S2.

## Criterio de cierre

- Los 5 E2E pasan compilando con S2.
- `python auditoria/verificar_harness_s2.py` reporta baseline 142, 0 altas.
- `python auditoria/oraculos/oraculo_r360_opensyn_e2e_s2.py` PASS.
- `python auditoria/contrastar.py --plan docs/plan_ME_r360_opensyn_e2e_s2.md` PASS.
- `python auditoria/verificar_alineacion.py` 0 brechas.
- Aprobación del Arquitecto registrada para los tests modificados.
