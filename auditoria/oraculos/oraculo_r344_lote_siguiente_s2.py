#!/usr/bin/env python3
# ============================================================================
# oraculo_r344_lote_siguiente_s2.py — Oráculo MTS del ME r344.
# Manual 1 §3.1 y Manual 9 §6.2: el lote migrado usa el compilador canónico S2
# y el ratchet de puertas S1 permanece sin altas con baseline reducido.
#
# cumple Manual 9 §1 (caché persistente en ~/.synapse/cache): el compilador S2
# reutiliza los .o del runtime SOLO si el sidecar coincide con el toolchain
# resuelto (`_gcc_exe`). S2 arma esa ruta como `<dir exe>/../../...`, sin
# normalizar, así que el strcmp con el sidecar canónico falla y cada compilación
# recompila sqlite3.c + runtime (~170 s) en vez de enlazar objetos (~2 s).
# Este oráculo exporta SYNAPSE_GCC_PATH con la ruta canónica del toolchain (el
# mismo gcc que S2 ya usaría) y calienta los objetos que falten, de modo que el
# gate complete dentro del plazo de contrastar sin cambiar qué se compila ni
# qué se prueba (los .o se validan por SHA-256 del fuente en el sidecar).
# ============================================================================
import hashlib
import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
BASELINE = RAIZ / "auditoria" / "harness_s1_baseline.txt"
ESPERADOS = 152
TESTS = [
    "tests/auditoria/test_r331_lsp_compila.py",
    "tests/integration/test_cluster_nodes.py",
    "tests/integration/test_cluster_raft.py",
    "tests/integration/test_opensyn_doctor.py",
    "tests/opensyn/test_installer.py",
    "tests/syquex/test_sandbox_cover_r196.py",
]
# Fuentes que S2 enlaza desde `~/.synapse/cache/runtime_obj/` (ver
# nucleo/principal.syn, bloque `_fuentes`).
FUENTES_RUNTIME = (
    ["synapse_rt.c"]
    + sorted(str(p.relative_to(RAIZ)).replace("\\", "/")
             for p in (RAIZ / "runtime" / "core").glob("*.c"))
    + ["axon/tweetnacl.c", "vendor/sqlite3/sqlite3.c",
       "nucleo/fine_tuning.c", "nucleo/distillation.c",
       "nucleo/quantization.c", "nucleo/federated.c"]
)


def _fallar(mensaje: str) -> None:
    print(f"FAIL: {mensaje}")
    sys.exit(1)


def _imprimir(texto: str) -> None:
    print(texto.encode("ascii", "replace").decode("ascii"))


def _gcc_canonico():
    """Toolchain C que S2 resuelve por cercanía al ejecutable."""
    candidatos = [
        os.environ.get("SYNAPSE_GCC_PATH", ""),
        os.environ.get("SYNAPSE_GCC", ""),
        str(RAIZ / "toolchain_gcc12" / "mingw64" / "bin" / "gcc.exe"),
        str(RAIZ / "tools" / "mingw64" / "bin" / "gcc.exe"),
        str(RAIZ / "mingw64" / "bin" / "gcc.exe"),
    ]
    for candidato in candidatos:
        if candidato and os.path.isfile(candidato):
            return candidato
    return None


def _sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for trozo in iter(lambda: f.read(1 << 20), b""):
            h.update(trozo)
    return h.hexdigest()


def _calentar_cache_runtime(gcc):
    """Compila a `~/.synapse/cache/runtime_obj/` los objetos ausentes o viejos.

    Escribe el sidecar en el formato que consumen S1 y S2:
    `<sha256 fuente>|<compiler>|-O2|<base_flags>|`. Un fallo de gcc no aborta el
    oráculo: los tests siguen siendo veraces, solo más lentos.
    """
    home = os.environ.get("USERPROFILE") or os.environ.get("HOME") or ""
    if not home:
        return
    cache = Path(home) / ".synapse" / "cache" / "runtime_obj"
    cache.mkdir(parents=True, exist_ok=True)
    base_flags = f'-fno-ident -I"{RAIZ}"'
    calentados = 0
    for fuente_rel in FUENTES_RUNTIME:
        fuente = RAIZ / fuente_rel
        if not fuente.is_file():
            continue
        nombre = fuente.stem
        obj = cache / f"{nombre}.o"
        sidecar = cache / f"{nombre}.o.sha"
        sha = _sha256(fuente)
        if obj.is_file() and sidecar.is_file():
            campos = sidecar.read_text(encoding="utf-8", errors="replace").split("|")
            if campos[0] == sha and len(campos) > 1 and campos[1] == gcc:
                continue
        res = subprocess.run(
            [gcc, "-O2", "-fno-ident", f"-I{RAIZ}", "-c", str(fuente),
             "-o", str(obj)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        if res.returncode != 0:
            _imprimir(f"AVISO: no se pudo calentar {nombre}.o: "
                      f"{(res.stderr or '')[-200:]}")
            continue
        sidecar.write_text(f"{sha}|{gcc}|-O2|{base_flags}|", encoding="utf-8")
        calentados += 1
    _imprimir(f"cache runtime: {calentados} objeto(s) compilado(s)")


def main() -> int:
    gcc = _gcc_canonico()
    if not gcc:
        _fallar("no se encontró el toolchain C canónico (SYNAPSE_GCC_PATH)")
    _imprimir(f"toolchain: {gcc}")
    _calentar_cache_runtime(gcc)

    env = dict(os.environ, SYNAPSE_GCC_PATH=gcc)
    fallidos = []
    for test in TESTS:
        pruebas = subprocess.run(
            [sys.executable, "-m", "pytest", test, "-q", "--no-header",
             "-p", "no:cacheprovider"],
            cwd=str(RAIZ), capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=1800, env=env,
        )
        _imprimir(f"== {test} ==\n{pruebas.stdout[-1200:]}")
        if pruebas.returncode != 0:
            fallidos.append(test)
    if fallidos:
        _fallar("tests migrados del lote r344 que no pasan con S2: "
                + ", ".join(fallidos))

    gate = subprocess.run(
        [sys.executable, "auditoria/verificar_harness_s2.py"],
        cwd=str(RAIZ), capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=300, env=env,
    )
    _imprimir(gate.stdout[-2000:])
    if gate.returncode != 0:
        _fallar("el ratchet detecta altas no congeladas sobre el repositorio")

    entradas = [l for l in BASELINE.read_text(encoding="utf-8").splitlines()
                if l.strip()]
    if len(entradas) != ESPERADOS:
        _fallar(f"baseline con {len(entradas)} entradas; se esperaban {ESPERADOS}")

    print(f"PASS: lote r344 migrado a S2; baseline ratchet en {ESPERADOS} sin altas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
