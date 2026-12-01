#!/usr/bin/env python3
# ============================================================================
# oraculo_r355b_paridad_punteros_s2.py — Oráculo MTS del ME r355b.
# Manual 2 §5.1 y §8.2: S2 infiere el tipo C de &expr/*expr (punteros) y
# honra --safe; el test E2E de borrow abort se migra a S2 y el ratchet baja
# de 149 a 148 sin altas.
# ============================================================================
import json
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
GATE = RAIZ / "auditoria" / "verificar_harness_s2.py"
APROB = RAIZ / "docs" / "gobernancia" / "aprobaciones_tests.json"
TEST = RAIZ / "tests" / "integration" / "test_e2e_borrow_abort.py"
R343 = RAIZ / "tests" / "auditoria" / "test_r343_ratchet_puertas_s1.py"
FIXTURE = RAIZ / "tests" / "validate_borrow_abort.syn"
BASELINE = 148

PRODUCCION = [
    "nucleo/generador/orquestador.syn",
    "nucleo/generator.syn",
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


def _compilador() -> Path:
    for rel in ("dist/bin/synapse.exe", "synapse.exe", "synapse_stage2.exe"):
        candidato = RAIZ / rel
        if candidato.is_file():
            return candidato
    _fallar("compilador canónico S2 no disponible")
    return Path()


def _punteros():
    comp = _compilador()
    with tempfile.TemporaryDirectory(prefix="r355b_") as td:
        exe = Path(td) / "borrow_abort.exe"
        r = subprocess.run(
            [str(comp), str(FIXTURE), "--safe", "-o", str(exe)],
            cwd=RAIZ, capture_output=True, text=True, timeout=600)
        if r.returncode != 0:
            _fallar(f"S2 no compila el fixture con --safe (rc={r.returncode}): "
                    f"{(r.stderr or '')[-300:]}")
        if not exe.is_file():
            _fallar("S2 no generó el binario del fixture")
        c_gen = RAIZ / "synapse_unity.c"
        if not c_gen.is_file():
            _fallar("no se encontró synapse_unity.c generado")
        c_texto = c_gen.read_text(encoding="utf-8", errors="replace")
        if "int64_t* ptr" not in c_texto:
            _fallar("el C generado no declara `int64_t* ptr`: la rama de "
                    "ExprObtenerDireccion no se aplicó")
        if "_G_safe_mode =" not in c_texto:
            _fallar("el C generado no inyecta `_G_safe_mode =`: --safe no se aplicó")
        ejec = subprocess.run([str(exe)], cwd=RAIZ, capture_output=True,
                              text=True, timeout=30)
        if ejec.returncode == 0:
            _fallar("el binario compilado con --safe NO abortó")
        return ejec.returncode


def _produccion():
    for rel in PRODUCCION:
        texto = _leer(rel)
        for marca in ("ExprObtenerDireccion", "ExprDereferencia",
                      "_eodt", "_edrl"):
            if marca not in texto:
                _fallar(f"{rel} no contiene la marca de paridad `{marca}`")
        if "cumple Manual 2 §5.1" not in texto and "cumple Manual 2 §8.2" not in texto:
            _fallar(f"{rel} no cita Manual 2 §5.1/§8.2")
    print("[2] producción: ramas &/* presentes en orquestador y generator")


def _test_migrado():
    texto = _leer("tests/integration/test_e2e_borrow_abort.py")
    for puerta in PUERTAS_S1:
        if puerta in texto:
            _fallar(f"el test migrado conserva la puerta S1 `{puerta}`")
    if ("compilador_canonico" not in texto
            and "resolver_compilador_canonico" not in texto):
        _fallar("el test no usa el compilador canónico S2")
    if '"-o"' not in texto:
        _fallar("el test no pasa -o al compilador canónico")
    if "timeout=600" not in texto:
        _fallar("el test no eleva el timeout de compilación a 600 s")
    if "--safe" not in texto:
        _fallar("el test no conserva la compilación con --safe")
    print("[3] test E2E migrado a S2 sin puertas S1")


def _ratchet():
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
    if datos.get("total") != BASELINE or datos.get("baseline") != BASELINE:
        _fallar(f"ratchet esperado {BASELINE}, total={datos.get('total')} "
                f"baseline={datos.get('baseline')}")
    if "tests/integration/test_e2e_borrow_abort.py" in datos.get("detalle", {}):
        _fallar("el test migrado sigue contado como puerta S1")
    print(f"[4] ratchet OK: {BASELINE} tests con S1, 0 altas")


def _r343():
    texto = _leer("tests/auditoria/test_r343_ratchet_puertas_s1.py")
    if f"== {BASELINE}" not in texto:
        _fallar(f"test_r343 no fija la expectativa {BASELINE}")
    print(f"[5] test_r343 fija el repositorio congelado en {BASELINE}")


def _aprobacion():
    datos = json.loads(APROB.read_text(encoding="utf-8"))
    entradas = [a for a in datos.get("aprobaciones", [])
                if a.get("me") == "r355b_paridad_punteros_s2"]
    if not entradas:
        _fallar("sin aprobación del Arquitecto para r355b_paridad_punteros_s2")
    if entradas[0].get("aprobado_por") != "Arquitecto":
        _fallar("la aprobación r355b no está firmada por el Arquitecto")
    aprobados = set(entradas[0].get("archivos", []))
    requeridos = {
        "tests/integration/test_e2e_borrow_abort.py",
        "tests/auditoria/test_r343_ratchet_puertas_s1.py",
    }
    if not requeridos <= aprobados:
        _fallar("aprobación r355b incompleta: faltan "
                f"{sorted(requeridos - aprobados)}")
    print("[6] aprobación del Arquitecto registrada para el test y el ratchet")


def main() -> int:
    rc = _punteros()
    print(f"[1] S2 --safe OK: `int64_t* ptr`, `_G_safe_mode` inyectado y "
          f"abort real (rc={rc})")
    _produccion()
    _test_migrado()
    _ratchet()
    _r343()
    _aprobacion()
    print("OK: r355b paridad de punteros S2 verificada")
    return 0


if __name__ == "__main__":
    sys.exit(main())
