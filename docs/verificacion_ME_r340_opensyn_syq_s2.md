# Verificación — ME r340_opensyn_syq_s2

| requisito | verificación | resultado |
|---|---|---|
| Manual 9 §6.2 CUMPLE — suite sobre el compilador nativo | `pytest tests/opensyn/test_os_syn_hw.py tests/opensyn/test_transpile.py -q` | 6 passed (248.12 s) |
| Manual 9 §5.7 CUMPLE — detección de hardware con S2 | `check std/os.syn` + `test_os_hw.syq --output` con `dist/bin/synapse.exe` | 3 passed; RAM/CPU/Arch OK |
| Manual 6 §1.1 CUMPLE — backend compartido | `synapse check` sobre el `.syq` generado por el transpiler | 3 passed |

## Gates

| check | resultado |
|---|---|
| `verificar_harness_s2.py` | 83 tests con S1, sin altas |
| `verificar_alineacion.py` | 0 brechas |
| `contrastar.py --plan docs/plan_ME_r340_opensyn_syq_s2.md` | PASS |

## Alcance

No hay archivos de producción modificados: el lote solo cambia el compilador de
dos tests opensyn. El ratchet de `main.py` no baja porque `test_os_syn_hw.py`
invocaba `pipeline.py` y `test_transpile.py` el parser S1 vía `compilar_texto`,
patrones que el ratchet actual no detecta (H-PARIDAD-S1-S2 sigue abierta).
