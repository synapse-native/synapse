# Verificación ME r355b_paridad_punteros_s2

Resultado medido el 2026-12-01 con `synapse.exe` reconstruido desde
`nucleo/generator.syn` y el fixture `tests/validate_borrow_abort.syn`.

- Manual 2 §5.1 — CUMPLE: `_syn_nativo_expr_tipo_c` devuelve `int64_t*` para
  `ExprObtenerDireccion` y el tipo base para `ExprDereferencia`; el C generado
  declara `int64_t* ptr` (antes `int64_t ptr`) y el binario `--safe` aborta con
  `0xC0000005`.
- Manual 2 §8.2 — CUMPLE: la inferencia de tipos C del generador S2 cubre las
  expresiones de dirección/desreferencia con paridad S1
  (`compilador/semantic_types.py:185-202`); `nucleo/generator.syn` se regeneró
  desde los submódulos.

## Evidencia ejecutada

- `auditoria/oraculos/oraculo_r355b_paridad_punteros_s2.py` → OK.
- `auditoria/verificar_harness_s2.py` → baseline 148, 0 altas
  (`main.py=75`, `pipeline.py=42`, `compilar_texto=44`).
- `test_e2e_borrow_abort.py` → S2 compila con `--safe -o` y el proceso aborta.

## Hallazgo

- **H-R355b-1 (ABIERTO, BAJO):** `nucleo/principal.syn:800` copia 20 bytes de
  una cadena de 27 (`"\n    _G_safe_mode = 1;\n    "`), por lo que el `1;` se
  trunca y la inyección queda `_G_safe_mode = _g_argc = argc;`. El valor es
  distinto de cero en la práctica (argc≥1), pero la inyección no es la
  declarada. Resolución asignada: ME de CLI de `principal.syn` para ajustar el
  tamaño del `memcpy` (o usar `strlen`), sin tocar el fix de punteros.
