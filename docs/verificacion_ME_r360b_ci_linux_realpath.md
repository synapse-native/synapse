# Verificación ME r360b - CI Linux: realpath con buffer PATH_MAX

Cambio: `nucleo/principal.syn` (normalización de `_gcc_exe`).
Oráculo: `auditoria/oraculos/oraculo_r360b_ci_linux_realpath.py`.

- Manual 9 §6.2 - CUMPLE: bootstrap normalizado con `_gcc_full[4096]` y copia con `snprintf` (`nucleo/principal.syn:719`).
- Manual 8 §4.1 - CUMPLE: el comando `synapse build` conserva su resolución de toolchain (`nucleo/principal.syn:863`).
- Manual 8 §4.2 - CUMPLE: los modos `--release`/`--debug` usan el GCC resuelto (`nucleo/principal.syn:925`).
- Manual 8 §3.1 - CUMPLE: el runtime/debugger determinista no se altera (`nucleo/principal.syn:1426`).
- Manual 8 §3.4 - CUMPLE: el CLI de debugger no se altera (`nucleo/principal.syn:1427`).
- Manual 2 §1.2 - CUMPLE: el archivo sigue en UTF-8 sin BOM (`nucleo/principal.syn:2`).
- Manual 2 §5.1 - CUMPLE: los contratos `requiere`/`garantiza` no cambian (`nucleo/principal.syn:56`).
