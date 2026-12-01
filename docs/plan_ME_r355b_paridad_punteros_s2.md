# Plan ME r355b — Paridad S2: punteros (&/*) y cierre de H-R355-2

## Objetivo

Cerrar **H-R355-2** (`S2 no honra --safe`) corrigiendo la causa raíz medida:
S2 ya parsea `--safe` e inyecta `_G_safe_mode`, pero su inferencia de tipos C no
tenía ramas para `ExprObtenerDireccion`/`ExprDereferencia`. El hoisting emitía
`int64_t ptr` para `ptr = &tmp`, el C generado era inválido y
`test_e2e_borrow_abort.py` no podía migrarse a S2.

Con el fix, S2 compila el fixture con `--safe` y el binario aborta
(`0xC0000005`). El test se migra a S2 y el baseline del ratchet baja de 149 a
148.

## Causa raíz y cambio

- `nucleo/generador/orquestador.syn`: `_syn_nativo_expr_tipo_c` gana dos ramas
  (antes del `return 0` final):
  - `ExprObtenerDireccion`: infiere el tipo C del operando y devuelve `<tipo>*`.
  - `ExprDereferencia`: infiere el tipo C del operando y quita el `*` final.
  Es el espejo de `compilador/semantic_types.py:185-202`.
- `nucleo/generator.syn`: regenerado con `python nucleo/_rebuild_generator.py`
  (archivo derivado; no se edita a mano).
- `tests/integration/test_e2e_borrow_abort.py`: deja de invocar `main.py` y usa
  `resolver_compilador_canonico()` con `--safe -o`; timeout de compilación
  120→600 s (el unity build del runtime tarda >120 s con caché fría). Las
  aserciones de comportamiento no cambian.
- `auditoria/harness_s1_baseline.txt`: regenerado en 148
  (`main.py` 76→75).
- `tests/auditoria/test_r343_ratchet_puertas_s1.py`: expectativa del
  repositorio congelado 149→148.

## Requisitos

requisito: Manual 2 §5.1
texto: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
implementacion: `_syn_nativo_expr_tipo_c` devuelve el tipo C correcto para `&expr`/`*expr` con paridad S1 (puntero al operando y tipo base del puntero); el hoisting de `funciones.syn` ya no cae al fallback `int64_t`, así que el C generado para `ptr = &tmp` es válido.
oraculo: auditoria/oraculos/oraculo_r355b_paridad_punteros_s2.py

requisito: Manual 2 §8.2
texto: "Synapse utiliza un algoritmo de inferencia de tipos basado en **Hindley‑Milner** (algoritmo W)."
implementacion: la inferencia de tipos C del generador S2 incluye las expresiones de dirección/desreferencia (paridad con `semantic_types.py`), sin depender del tipo por defecto del llamador; `nucleo/generator.syn` se regenera desde los submódulos.
oraculo: auditoria/oraculos/oraculo_r355b_paridad_punteros_s2.py

## Riesgos

- Modificar tests existentes exige aprobación del Arquitecto registrada en
  `docs/gobernancia/aprobaciones_tests.json` (test migrado + ratchet).
- El `--safe` inyecta `_G_safe_mode` con un `memcpy(..., 20)` sobre una cadena
  de 27 bytes: el `1;` se trunca y el valor real queda `_g_argc = argc`
  (no cero). Se registra como **H-R355b-1** con resolución asignada; el test
  solo exige que `--safe` active las comprobaciones y aborte.
- No se toca `nucleo/principal.syn` (archivo de 7 secciones en el mapa) para no
  mezclar el fix de punteros con el defecto de inyección.

## Criterio de cierre

- `test_e2e_borrow_abort.py` pasa con S2 (`--safe`, aborta).
- C generado contiene `int64_t* ptr` con `--safe` (y sin él).
- `python auditoria/verificar_harness_s2.py` reporta baseline 148, 0 altas.
- `python auditoria/contrastar.py --plan docs/plan_ME_r355b_paridad_punteros_s2.md` PASS.
- `python auditoria/verificar_alineacion.py` 0 brechas.
- Aprobación del Arquitecto registrada para los tests modificados.
