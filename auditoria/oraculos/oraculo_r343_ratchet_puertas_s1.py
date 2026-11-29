#!/usr/bin/env python3
# ============================================================================
# oraculo_r343_ratchet_puertas_s1.py — Oráculo MTS del ME r343 (H-R340-1).
# Manual 9 §6.2 y Manual 1 §3.1: el ratchet S2 debe congelar TODAS las puertas
# de S1 (main.py, módulo pipeline con entradas S1, compilar_texto), no sólo
# main.py, y rechazar altas nuevas. Se ejecuta la regresión r343 y el gate
# sobre el repositorio, y se verifica el baseline regenerado (158 entradas).
# ============================================================================
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
TEST = "tests/auditoria/test_r343_ratchet_puertas_s1.py"
BASELINE = RAIZ / "auditoria" / "harness_s1_baseline.txt"
ESPERADOS = 158


def _fallar(mensaje: str) -> None:
    print(f"FAIL: {mensaje}")
    sys.exit(1)


def _imprimir(texto: str) -> None:
    # La consola de Windows (cp1252) no puede escribir guiones largos ni
    # reemplazos: se normaliza sin alterar el veredicto.
    print(texto.encode("ascii", "replace").decode("ascii"))


pruebas = subprocess.run(
    [sys.executable, "-m", "pytest", TEST, "-q", "--no-header",
     "-p", "no:cacheprovider"],
    cwd=str(RAIZ), capture_output=True, text=True, encoding="utf-8",
    errors="replace", timeout=300,
)
_imprimir(pruebas.stdout[-3000:])
if pruebas.returncode != 0:
    _fallar("la regresión r343 no pasa")

gate = subprocess.run(
    [sys.executable, "auditoria/verificar_harness_s2.py"],
    cwd=str(RAIZ), capture_output=True, text=True, encoding="utf-8",
    errors="replace", timeout=300,
)
_imprimir(gate.stdout[-2000:])
if gate.returncode != 0:
    _fallar("el ratchet detecta altas no congeladas sobre el repositorio")

entradas = [l for l in BASELINE.read_text(encoding="utf-8").splitlines()
            if l.strip()]
if len(entradas) != ESPERADOS:
    _fallar(f"baseline con {len(entradas)} entradas; se esperaban {ESPERADOS}")

print(f"PASS: ratchet S2 cubre las tres puertas con baseline de {ESPERADOS} "
      "archivos congelados")
