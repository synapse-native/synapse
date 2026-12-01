# Verificación ME r355c — Inyección completa de `--safe`

**Fecha:** 2026-12-01
**Alcance:** `nucleo/principal.syn` (bloque M22.5, inyección en el `main` del C generado)
**Cierra:** H-R355b-1

## Cumplimiento

- Manual 8 §4.2 — "| `--safe` | Activa verificación formal (ATP). |": **CUMPLE**. El
  flag inyecta la asignación completa `_G_safe_mode = 1;` al inicio del `main`
  del C generado. Evidencia: `nucleo/principal.syn:802`.
- Manual 8 §4.1 — "| `synapse build <archivo>` | Compila el archivo (`.syn` o
  `.syq`) a binario. |": **CUMPLE**. La inyección ocurre en el camino de
  compilación documentado, sin cambiar su CLI. Evidencia: `nucleo/principal.syn:801`.
- Manual 9 §6.2 — "La verificación del bootstrap (diff 0 bytes).": **CUMPLE**. El
  compilador se reconstruyó con `build.py --skip-test`; S2==S3 byte a byte.
  Evidencia: `nucleo/principal.syn:803`.

Oráculo: `auditoria/oraculos/oraculo_r355c_safe_inyeccion.py`.

## Causa raíz

El bloque copiaba 20 bytes de una cadena de 27
(`"\n    _G_safe_mode = 1;\n    "`): el `memcpy` cortaba en `"_G_safe_mode = "` y
el `memmove` desplazaba 20, así que el C generado quedaba con
`_G_safe_mode = _g_argc = argc;`. Funcionaba por accidente (`argc >= 1`), pero la
declaración pretendida nunca se escribía y cualquier cambio del preámbulo de
`main` lo habría roto en silencio.

## Mediciones

| Chequeo | Resultado |
|---|---|
| Build con bootstrap | `S2==S3 sha aa0290662a10` |
| Binarios distribuidos (`synapse.exe`, `dist/bin/synapse.exe`) | refrescados desde la etapa 2; `oraculo_r252 --estricto` PASS |
| C generado con `--safe` | contiene `_G_safe_mode = 1;` al inicio de `main`; sin `_G_safe_mode = _g_argc` |
| C generado sin `--safe` | sin inyección (control) |
| `test_e2e_borrow_abort.py` (usa `--safe -o` con S2) | 1 passed (2,61 s) |
| `oraculo_r252_paridad_bootstrap.py --estricto` | PASS (S2==S3 y distribuidos coincidentes) |
| `alineacion.py --verificar` | OK, evidencia `72d2850aa1d22921` |
| `contrastar.py --plan` | PASS |
| `verificar_harness_s2.py` | 148 sin altas |

## Nota de estado del repositorio

Antes de este ME los binarios distribuidos estaban desfasados respecto de la
etapa 2 (`d1017cb6cf351d44` vs `aa0290662a108c0f`): `oraculo_r252 --estricto`
fallaba. Quedaron refrescados como parte de la verificación.
