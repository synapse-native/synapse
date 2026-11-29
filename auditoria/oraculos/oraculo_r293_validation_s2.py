#!/usr/bin/env python3
# ============================================================================
# oraculo_r293_validation_s2.py — Oráculo MTS del ME r293.
# Manual 6 §1.1 (backend compartido): validation_loop.syn debe compilarse con
# el compilador canónico S2 y ejecutar su bucle real. La suite completa tarda
# ~22 min (6 compilaciones nativas), más que el plazo del gate contrastar;
# este oráculo ejecuta el caso representativo de compilación + corrección.
# ============================================================================
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
TEST = ("tests/opensyn/test_validation_loop_comportamiento.py::"
        "test_codigo_corregible_verde_en_segundo_intento")

resultado = subprocess.run(
    [sys.executable, "-m", "pytest", TEST, "-q", "--no-header",
     "-p", "no:cacheprovider"],
    cwd=str(RAIZ),
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace",
    timeout=850,
)
print(resultado.stdout[-3000:])
print(resultado.stderr[-1500:])
if resultado.returncode != 0:
    print("FAIL: validation_loop no compila/ejecuta con S2")
    sys.exit(1)
print("PASS: validation_loop compilado y ejecutado con el compilador canónico S2")
