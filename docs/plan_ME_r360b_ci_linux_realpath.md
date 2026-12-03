# Plan ME r360b - CI Linux: realpath con buffer PATH_MAX

## Contexto

El job Linux de la matriz `test` aborta al construir el bootstrap:

```
*** buffer overflow detected ***
__realpath_chk
realpath
generar_etapa (nucleo/principal.syn)
```

Este PR incorpora la normalización de `_gcc_exe` introducida en r352 y corrige su buffer: el C emitido declaraba `char _gcc_full[1200]` y lo pasaba a `realpath()`.
glibc fortify exige que el buffer de salida tenga al menos `PATH_MAX` (4096);
con 1200 aborta antes de llegar a `[Synapse] GCC:`. En Windows no ocurre porque
la rama `_WIN32` usa `GetFullPathNameA`.

## Requisito

requisito: Manual 9 §6.2
texto: "La verificación del bootstrap (diff 0 bytes)."
implementacion: el bootstrap debe poder ejecutarse en cada target Linux/macOS; `_gcc_full` pasa a `[4096]` y la copia a `_gcc_exe` usa `snprintf`, sin `strcpy`.
oraculo: auditoria/oraculos/oraculo_r360b_ci_linux_realpath.py

## Cambio

- `nucleo/principal.syn`, normalización de `_gcc_exe` (r352) en ambas ramas:
  - `char _gcc_full[1200];` -> `char _gcc_full[4096];`
  - `strcpy(_gcc_exe, _gcc_full)` -> `snprintf(_gcc_exe, sizeof _gcc_exe, "%s", _gcc_full)`
- Misma corrección defensiva en la rama `_WIN32`:
  - `GetFullPathNameA` recibe `sizeof _gcc_full` y valida contra ese tamaño.
  - La copia usa `snprintf`.
- Se conserva `_gcc_exe[1200]`; la copia queda acotada y no desborda.

## Verificación

- `python auditoria/oraculos/oraculo_r360b_ci_linux_realpath.py`
- `python auditoria/alineacion.py --verificar --me r360b_ci_linux_realpath`
- `python auditoria/contrastar.py --plan docs/plan_ME_r360b_ci_linux_realpath.md`
- CI: `python build.py --skip-test` en Linux debe superar el bootstrap y llegar a compilar.

## Riesgo y reversión

El cambio no altera la semántica de resolución del toolchain: solo amplía el
buffer y reemplaza una copia no acotada por `snprintf`. Revertir es restaurar
las dos líneas de `_gcc_full` y la copia; el crash de glibc reaparece.
