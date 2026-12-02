# Plan ME r357 — Paridad FFI de colecciones en S2 (cierre de H-R354-1)

## Objetivo

Que el compilador nativo S2 compile el `externo funcion` de las colecciones del
runtime (`_syn_lista_*`, `_syn_mapa_*`) con la misma convención C que S1, de modo
que `tests/unit/test_puente_ffi_lista_mapa.py` pueda migrarse a S2 sin maquillar
sus aserciones.

## Causa raíz

S2 emite un prototipo por cada `externo funcion` usando los tipos .syn (handle
`entero` → `int64_t`, clave `texto` → `CadenaSegura`), pero el preludio ya
declara esos mismos símbolos con la firma C real (`void*`/`const char*`). gcc
rechaza el C generado con 16 `conflicting types` (rc=5). S1 no tiene el problema
porque omite el prototipo cuando el nombre está en `_C_FUNCTIONS_NEED_DATOS`
(`compilador/generator/emit_declarations.py:404`) y castea el sitio de llamada
en `emit_expressions.py` (handle ↔ `void*`, clave ↔ `.datos`, retorno ↔
`intptr_t`).

Además, el preludio nativo no declaraba `_syn_lista_limpiar` ni
`_syn_mapa_limpiar`, que S1 sí emite (`compilador/generator/generator.py:807-808`).

## Cambio

- `nucleo/generador/orquestador.syn`
  - `gen_externo_runtime_ya_declarado()`: lista de los 18 FFI de colección que
    el preludio ya prototipa; el emisor de `DeclaracionExterna` no reemite el
    prototipo para ellos (paridad S1).
  - Preludio: se agregan `_syn_lista_limpiar(void*)` y `_syn_mapa_limpiar(void*)`.
- `nucleo/generador/expr_eval.syn`
  - `gen_ffi_coleccion_llamada()`: emite el sitio de llamada con los casts de
    paridad S1 (`(void*)(intptr_t)(x)` para handles, `(x).datos` para claves,
    `(intptr_t)` para retornos que el .syn declara `entero` y el C devuelve
    `void*`).
- `nucleo/generator.syn`: regenerado con `nucleo/_rebuild_generator.py`.
- Test migrado a S2 con `-o` (aprobación del Arquitecto en
  `aprobaciones_tests.json`), driver ampliado a `mapa_claves`/`mapa_valores`.
- Baseline del ratchet 148 → 147 (`main.py` 75 → 74).

## Requisitos

requisito: Manual 6 §3.1
texto: "Tanto Synapse como Syquex permiten declarar funciones de C con la palabra clave `externo`."
implementacion: el emisor nativo de `DeclaracionExterna` usa la firma C
canónica que ya vive en el preludio para los FFI de colección, en vez de
redeclararlos con los tipos .syn, y el sitio de llamada castea handle/clave
igual que S1. Un `externo funcion` de estos símbolos vuelve a ser compilable en
S2.
oraculo: auditoria/oraculos/oraculo_r357_paridad_ffi_mapa.py

requisito: Manual 2 §5.1
texto: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
implementacion: las dos funciones nuevas del generador
(`gen_externo_runtime_ya_declarado`, `gen_ffi_coleccion_llamada`) llevan
`requiere`/`garantiza` booleanos y no alteran los contratos de los wrappers de
`nucleo/puente_ffi_lista_mapa.syn`.
oraculo: auditoria/oraculos/oraculo_r357_paridad_ffi_mapa.py

## Riesgos

- El preludio y la lista de nombres deben quedar sincronizados: si se agrega un
  FFI de colección al preludio sin sumarlo a la lista, vuelve el conflicto (y el
  oráculo lo detecta por el prototipo duplicado).
- Los casts se aplican sólo a los 18 nombres conocidos; un `externo funcion`
  de otro símbolo conserva el comportamiento anterior (sin cambio de alcance).

## Criterio de cierre

- `python build.py --skip-test` OK con S2==S3.
- `python auditoria/oraculos/oraculo_r357_paridad_ffi_mapa.py` PASS.
- `pytest tests/unit/test_puente_ffi_lista_mapa.py tests/auditoria/test_r343_ratchet_puertas_s1.py` verde.
- `python auditoria/contrastar.py --plan docs/plan_ME_r357_paridad_ffi_mapa.md` PASS.
- `python auditoria/verificar_alineacion.py` 0 brechas.
- `python auditoria/verificar_harness_s2.py` 147 sin altas.
