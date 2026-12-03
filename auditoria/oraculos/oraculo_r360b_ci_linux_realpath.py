#!/usr/bin/env python3
# ============================================================================
# Oraculo r360b: buffer de realpath apto para glibc fortify.
#
# La CI Linux abortaba con __realpath_chk porque el C emitido por
# nucleo/principal.syn pasaba un buffer de 1200 bytes a realpath(). glibc
# exige que el buffer de salida tenga al menos PATH_MAX (4096). Este oraculo
# fija el invariante en la fuente S2: buffer de 4096 y copia a _gcc_exe sin
# desbordamiento.
# ============================================================================

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
FUENTE = RAIZ / "nucleo" / "principal.syn"

texto = FUENTE.read_text(encoding="utf-8")
errores = []

tamanos = [int(m) for m in re.findall(r"char _gcc_full\[(\d+)\];", texto)]
if len(tamanos) < 2:
    errores.append("faltan los buffers _gcc_full de Windows y POSIX")
for tamano in tamanos:
    if tamano < 4096:
        errores.append(f"_gcc_full[{tamano}] es menor que PATH_MAX (4096)")

if "realpath(_gcc_exe, _gcc_full)" not in texto:
    errores.append("no se encontro la llamada realpath(_gcc_exe, _gcc_full)")
if "strcpy(_gcc_exe, _gcc_full)" in texto:
    errores.append("persiste la copia insegura strcpy(_gcc_exe, _gcc_full)")
if r'snprintf(_gcc_exe, sizeof _gcc_exe, \"%s\", _gcc_full)' not in texto:
    errores.append("falta la copia segura con snprintf para _gcc_full")
if "GetFullPathNameA(_gcc_exe, (unsigned long)sizeof _gcc_full, _gcc_full, 0)" not in texto:
    errores.append("GetFullPathNameA no usa el tamano real de _gcc_full")
if "_gcc_fn < (unsigned long)sizeof _gcc_full" not in texto:
    errores.append("la validacion de GetFullPathNameA no usa sizeof _gcc_full")

if errores:
    for error in errores:
        print(f"ERROR: {error}")
    sys.exit(1)

print("PASS: realpath y GetFullPathNameA usan _gcc_full[4096]; "
      "la copia a _gcc_exe es con snprintf.")
