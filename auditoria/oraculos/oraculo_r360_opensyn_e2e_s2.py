#!/usr/bin/env python3
# ============================================================================
# oraculo_r360_opensyn_e2e_s2.py — Oráculo MTS del ME r360.
# cumple Manual 1 §3.1: los E2E de OpenSyn usan el pipeline compartido S2.
# cumple Manual 9 §6.2: el ratchet de puertas S1 queda sin altas en 142.
# ============================================================================
import json
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
GATE = RAIZ / "auditoria" / "verificar_harness_s2.py"
APROB = RAIZ / "docs" / "gobernancia" / "aprobaciones_tests.json"
R343 = RAIZ / "tests" / "auditoria" / "test_r343_ratchet_puertas_s1.py"
ESPERADOS = 142
ME = "r360_opensyn_e2e_s2"

MIGRADOS = [
    "tests/auditoria/test_eof_menu_bienvenida.py",
    "tests/auditoria/test_oraculos_config_ruta.py",
    "tests/auditoria/test_oraculos_eof_cierre.py",
    "tests/auditoria/test_oraculos_eof_runtime.py",
    "tests/auditoria/test_oraculos_opensyn_exe.py",
]
PUERTAS_S1 = ["main.py", "pipeline.py", "compilar_texto",
              "compilar_desde_texto", "ejecutar_compilador"]


def _fallar(mensaje: str) -> None:
    print(f"FAIL: {mensaje}")
    sys.exit(1)


def _leer(rel: str) -> str:
    ruta = RAIZ / rel
    if not ruta.is_file():
        _fallar(f"archivo ausente: {rel}")
    return ruta.read_text(encoding="utf-8")


def _gate() -> None:
    with tempfile.TemporaryDirectory() as td:
        ev = Path(td) / "ev.json"
        r = subprocess.run(
            [sys.executable, str(GATE), "--json", str(ev)],
            cwd=RAIZ, capture_output=True, text=True, timeout=600)
        if r.returncode != 0:
            _fallar(f"ratchet rc={r.returncode}\n{r.stdout}\n{r.stderr}")
        datos = json.loads(ev.read_text(encoding="utf-8"))
    if datos.get("resultado") != "PASS":
        _fallar(f"ratchet no PASS: {datos.get('resultado')}")
    if datos.get("total") != ESPERADOS or datos.get("baseline") != ESPERADOS:
        _fallar(f"ratchet esperado {ESPERADOS}, total={datos.get('total')} "
                f"baseline={datos.get('baseline')}")
    print(f"[1] ratchet OK: {ESPERADOS} tests con S1, 0 altas")


def _migrados() -> None:
    for rel in MIGRADOS:
        texto = _leer(rel)
        for puerta in PUERTAS_S1:
            if puerta in texto:
                _fallar(f"{rel} conserva puerta S1 '{puerta}'")
        if "resolver_compilador_canonico" not in texto:
            _fallar(f"{rel} no usa resolver_compilador_canonico")
        if '"-o"' not in texto:
            _fallar(f"{rel} no pasa -o al compilador canónico")
    print(f"[2] {len(MIGRADOS)} E2E de OpenSyn migrados sin puertas S1")


def _aprobacion() -> None:
    datos = json.loads(APROB.read_text(encoding="utf-8"))
    entradas = [a for a in datos.get("aprobaciones", []) if a.get("me") == ME]
    if not entradas:
        _fallar(f"sin aprobación del Arquitecto para {ME}")
    aprobados = set(entradas[0].get("archivos", []))
    if entradas[0].get("aprobado_por") != "Arquitecto":
        _fallar(f"la aprobación {ME} no está firmada por el Arquitecto")
    faltan = set(MIGRADOS) | {"tests/auditoria/test_r343_ratchet_puertas_s1.py"}
    if not faltan <= aprobados:
        _fallar(f"aprobación {ME} incompleta: faltan {sorted(faltan - aprobados)}")
    print("[3] aprobación del Arquitecto registrada para el lote")


def _r343() -> None:
    texto = _leer("tests/auditoria/test_r343_ratchet_puertas_s1.py")
    if f"== {ESPERADOS}" not in texto:
        _fallar(f"test_r343 no fija la expectativa {ESPERADOS}")
    print(f"[4] test_r343 fija el repositorio congelado en {ESPERADOS}")


def main() -> int:
    _gate()
    _migrados()
    _aprobacion()
    _r343()
    print("OK: r360 E2E OpenSyn S2 verificado (baseline 142)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
