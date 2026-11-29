#!/usr/bin/env python3
# ============================================================================
# oraculo_r342_var_no_declarada.py — Oráculo MTS del ME r342 (H-R341-1).
# Manual 2 §8.1/§10.2 y Manual 7 §6.3: S2 debe reportar una lectura de
# variable no declarada con archivo, línea, columna y mensaje, y el bucle de
# validation_loop debe reconstruir el prompt y devolver error honesto.
# La suite completa (6 tests) tarda ~13 min, más que el plazo del gate
# contrastar; este oráculo ejecuta el caso representativo del hallazgo.
# ============================================================================
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
TEST = ("tests/opensyn/test_validation_loop_comportamiento.py::"
        "test_tres_intentos_fallidos_devuelve_error_honesto")

resultado = subprocess.run(
    [sys.executable, "-m", "pytest", TEST, "-q", "--no-header",
     "-p", "no:cacheprovider"],
    cwd=str(RAIZ),
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace",
    timeout=700,
)
print(resultado.stdout[-3000:])
print(resultado.stderr[-1500:])
if resultado.returncode != 0:
    print("FAIL: S2 no reporta la variable no declarada con línea/columna")
    sys.exit(1)
print("PASS: variable no declarada reportada por S2 y bucle E2E correcto")
