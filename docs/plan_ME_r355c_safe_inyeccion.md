# Plan ME r355c — Inyección completa de `--safe` (cierre de H-R355b-1)

## Objetivo

Que `synapse build --safe` inyecte literalmente `_G_safe_mode = 1;` en el
`main` del C generado. Hoy inyecta 20 de los 27 bytes de la cadena y el
resultado real es `_G_safe_mode = _g_argc = argc;`: funciona por accidente
(`argc >= 1`) pero no es la declaración pretendida, y cualquier cambio futuro en
el preámbulo de `main` lo rompería en silencio.

## Causa raíz y cambio

- `nucleo/principal.syn` (bloque M22.5, ~línea 795): el `memmove`/`memcpy` usa
  la constante `20` sobre una cadena de 27 bytes
  (`"\n    _G_safe_mode = 1;\n    "`). Se reemplaza por
  `static const char _safe_iny[]` + `sizeof(_safe_iny) - 1`, de modo que el
  desplazamiento y la copia se miden con el tamaño real de la cadena.
- No cambia el contrato del flag ni el resto del bloque: sólo el tamaño.
- El binario S2 se reconstruye con `build.py --skip-test` (S2==S3 verificado
  por el propio build); `dist/bin/synapse.exe` no está versionado.

## Requisitos

requisito: Manual 8 §4.2
texto: "| `--safe` | Activa verificación formal (ATP). |"
implementacion: al activarse `--safe`, el compilador inyecta en el `main` del C
generado la asignación completa `_G_safe_mode = 1;`, que es la que consumen las
comprobaciones de `emision_c.syn`/`expr_eval.syn` (`extern int _G_safe_mode`),
en lugar de una asignación truncada que dependía del valor de `argc`.
oraculo: auditoria/oraculos/oraculo_r355c_safe_inyeccion.py

requisito: Manual 9 §6.2
texto: "La verificación del bootstrap (diff 0 bytes)."
implementacion: el cambio vive en `nucleo/principal.syn`, así que el compilador
se reconstruye con `build.py`, que exige S2==S3 byte a byte antes de desplegar;
el oráculo compila con el binario desplegado y falla si el binario es anterior a
la fuente (exe stale).
oraculo: auditoria/oraculos/oraculo_r355c_safe_inyeccion.py

## Riesgos

- El texto inyectado se emite como líneas `asm("...")`: un error de escape deja
  el C generado inválido y el build falla en gcc, no en Synapse. El oráculo
  compila un programa real con `--safe`, así que lo detecta.
- `_G_safe_mode` debe estar declarado en el C generado; ya lo emite
  `nucleo/generador/orquestador.syn:162` (`int _G_safe_mode;`).
- No se tocan tests existentes ni el baseline del ratchet: es un ME de
  producción con oráculo nuevo.

## Criterio de cierre

- `python build.py --skip-test` OK con S2==S3.
- Oráculo PASS: con `--safe` el C generado contiene `_G_safe_mode = 1;` y no
  `_G_safe_mode = _g_argc`; sin `--safe` no hay inyección.
- `python auditoria/contrastar.py --plan docs/plan_ME_r355c_safe_inyeccion.md` PASS.
- `python auditoria/verificar_alineacion.py` 0 brechas.
- `python auditoria/verificar_harness_s2.py` 148 sin altas.
