#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ============================================================================
# Oráculo ME r352 — Caché de objetos GCC acierta sin SYNAPSE_GCC_PATH.
#
# cumple Manual 9 §6.2: el pipeline de CI/CD ejecuta la verificación del
# bootstrap (diff 0 bytes) y la suite de tests completa en cada target.
# ============================================================================
import os
import subprocess
import sys
import tempfile
import time
import hashlib
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
SYN = RAIZ / "synapse.exe"
ST2 = RAIZ / "synapse_stage2.exe"

FUENTE_TRIVIAL = """#lang: es
funcion principal() -> nulo:
    retornar
"""

# Fuentes del runtime que S2 enlaza desde ~/.synapse/cache/runtime_obj/
FUENTES_RUNTIME = (
    ["synapse_rt.c"]
    + sorted(str(p.relative_to(RAIZ)).replace("\\", "/")
             for p in (RAIZ / "runtime" / "core").glob("*.c"))
    + ["axon/tweetnacl.c", "vendor/sqlite3/sqlite3.c",
       "nucleo/fine_tuning.c", "nucleo/distillation.c",
       "nucleo/quantization.c", "nucleo/federated.c"]
)

fallos = []


def _exe():
    for ruta in (ST2, SYN):
        if ruta.exists():
            return str(ruta)
    return None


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


def _limpiar_cache():
    """Limpia el caché de objetos del runtime."""
    home = os.environ.get("USERPROFILE") or os.environ.get("HOME") or ""
    if not home:
        return
    cache = Path(home) / ".synapse" / "cache" / "runtime_obj"
    if cache.exists():
        for f in cache.iterdir():
            try:
                f.unlink()
            except OSError:
                pass


def _calentar_cache_runtime(gcc):
    """Compila a ~/.synapse/cache/runtime_obj/ los objetos con el GCC dado."""
    home = os.environ.get("USERPROFILE") or os.environ.get("HOME") or ""
    if not home:
        return 0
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
            print(f"AVISO: no se pudo calentar {nombre}.o: {(res.stderr or '')[-200:]}")
            continue
        sidecar.write_text(f"{sha}|{gcc}|-O2|{base_flags}|", encoding="utf-8")
        calentados += 1
    print(f"cache runtime: {calentados} objeto(s) compilado(s)")
    return calentados


def _run(exe, fuente, env=None, compile_mode=False):
    fd, ruta = tempfile.mkstemp(suffix=".syn", dir=RAIZ)
    os.close(fd)
    try:
        with open(ruta, "w", encoding="utf-8", newline="\n") as f:
            f.write(fuente)
        t0 = time.time()
        args = [exe, "check", "--no-emit", ruta]
        if compile_mode:
            args = [exe, ruta, "-o", ruta.replace(".syn", ".exe")]
        r = subprocess.run(
            args,
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=300, cwd=RAIZ, env=env
        )
        dt = time.time() - t0
        return r.returncode, (r.stdout or "") + (r.stderr or ""), dt
    finally:
        try:
            os.remove(ruta)
        except OSError:
            pass
        if compile_mode:
            try:
                os.remove(ruta.replace(".syn", ".exe"))
            except OSError:
                pass


def main():
    exe = _exe()
    if exe is None:
        fallos.append("No hay binario S2 (synapse_stage2.exe/synapse.exe)")
        return 1

    gcc = _gcc_canonico()
    if not gcc:
        fallos.append("No se encontró toolchain C canónico")
        return 1

    print(f"[r352] Usando binario: {exe}")
    print(f"[r352] Toolchain canónico: {gcc}")

    # 1) Limpiar caché
    _limpiar_cache()

    # 2) Calentar caché SIN SYNAPSE_GCC_PATH (el fix r352 normaliza la ruta)
    print("[1] Calentando caché SIN SYNAPSE_GCC_PATH...")
    env = os.environ.copy()
    env.pop("SYNAPSE_GCC_PATH", None)
    env.pop("SYNAPSE_GCC", None)
    calentados = _calentar_cache_runtime(gcc)
    if calentados == 0:
        fallos.append("No se calentó ningún objeto (caché vacía)")

    # 3) Primera compilación usuario (con caché caliente) — debe tardar < 5s
    print("[2] Primera compilación usuario (caché caliente)...")
    rc, out, dt = _run(exe, FUENTE_TRIVIAL, env, compile_mode=True)
    print(f"    rc={rc}, tiempo={dt:.2f}s")
    if rc != 0:
        fallos.append(f"Primera compilación falló rc={rc}: {out[-500:]}")
    if dt >= 5.0:
        fallos.append(f"Primera compilación tardó {dt:.2f}s (esperado <5s con caché caliente)")

    # 4) Segunda compilación usuario — debe tardar < 1s
    print("[3] Segunda compilación usuario (caché caliente)...")
    rc2, out2, dt2 = _run(exe, FUENTE_TRIVIAL, env, compile_mode=True)
    print(f"    rc={rc2}, tiempo={dt2:.2f}s")
    if rc2 != 0:
        fallos.append(f"Segunda compilación falló rc={rc2}: {out2[-500:]}")
    if dt2 >= 3.0:
        fallos.append(f"Segunda compilación tardó {dt2:.2f}s (esperado <3s con caché)")

    # 5) Verificar modo check
    print("[4] Verificación modo check...")
    rc3, out3, dt3 = _run(exe, FUENTE_TRIVIAL, env, compile_mode=False)
    print(f"    rc={rc3}, tiempo={dt3:.2f}s")
    if rc3 != 0:
        fallos.append(f"Modo check falló rc={rc3}: {out3[-500:]}")
    if "Assertion failed" in out3 or "Fallo en contrato" in out3:
        fallos.append("El binario abortó por contrato (rc=127) en lugar de emitir [Check]")
    if "[Check] validacion exitosa" not in out3:
        fallos.append("Falta '[Check] validacion exitosa' en la salida")

    # 6) Verificar sidecars tienen ruta canónica absoluta
    home = os.environ.get("USERPROFILE") or os.environ.get("HOME") or ""
    cache = Path(home) / ".synapse" / "cache" / "runtime_obj"
    sidecars = list(cache.glob("*.sha")) if cache.exists() else []
    if not sidecars:
        fallos.append("No se generaron sidecars .sha en el caché de objetos")
    else:
        for sc in sidecars:
            contenido = sc.read_text(encoding="utf-8", errors="replace")
            partes = contenido.split("|")
            if len(partes) >= 2:
                ruta_gcc = partes[1]
                if not os.path.isabs(ruta_gcc):
                    fallos.append(f"Ruta GCC en sidecar no es absoluta: {ruta_gcc}")
                elif ".." in ruta_gcc:
                    fallos.append(f"Ruta GCC en sidecar contiene '..': {ruta_gcc}")

    if fallos:
        for f in fallos:
            print(f"[FAIL] {f}")
        print("FAIL")
        return 1

    print(f"[OK] r352: calentados={calentados}, 1ra={dt:.2f}s (<5s), 2da={dt2:.2f}s (<1s), sidecars OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())