# Verificación — ME r338_suite_baseline_medida

CUMPLE.

## Verificación

| requisito | verificación | resultado |
|---|---|---|
| Manual 9 §6.2 — CUMPLE — comparación no vacua | `pytest tests/auditoria/test_r338_suite_baseline_medida.py tests/auditoria/test_verificar_suite.py -q` | 7 passed |
| Manual 1 §7.2 — CUMPLE — línea base de las diez suites | `verificar_suite.py --baseline` + medición CI `45928455897` | 10 suites, 3.215 tests, 246 skips |

| check | resultado |
|---|---|
| `verificar_suite.py` | OK: 3.215 tests, 246 skips, sin altas |
| `contrastar.py --plan docs/plan_ME_r338_suite_baseline_medida.md` | PASS |
| `verificar_alineacion.py` | 0 brechas |
