# Plan ME r359 — Paridad S2 para compilar `opensyn/principal.syn` (H-R358-2)

## Objetivo

Cerrar **H-R358-2**: con el secuestro por nombre ya corregido (r358), S2 intenta
compilar `opensyn/principal.syn` y falla con 23 errores de gcc en 5 clases.
Este ME corrige las 3 causas raíz del emisor C nativo para que el archivo
compile completo y el bootstrap S2==S3 se conserve.

## Causa raíz

1. **Constante de módulo con inicializador no constante.**
   `constante MODO_DEFAULT = MODO_ASK` se emite como
   `int64_t MODO_DEFAULT = MODO_ASK;` a nivel de archivo. En C un global sólo
   admite inicializadores constantes; `MODO_ASK` es otra variable global →
   `initializer element is not constant`. S1 ya emite `#define` para
   inicializadores no constantes (`compilador/generator/emit_declarations.py`,
   `_es_inicializador_constante` / `visitar_constante`).

2. **El escáner de constantes no hereda el tipo de un identificador.**
   `nucleo/generador/escaneo.syn` marca toda constante como texto salvo que el
   RHS sea un literal escalar. `MODO_DEFAULT = MODO_ASK` tiene RHS
   `Identificador`, así que `_G_native_consts_txt=1`; el hoisting de
   `nucleo/generador/funciones.syn` declara `CadenaSegura modo` y gcc rechaza
   las asignaciones/argumentos enteros (`nombre_modo`, `tui_comando`,
   `tui_agente`, etc.). S1 resuelve el tipo del identificador recursivamente
   (`tipo_de_expr`).

3. **`concat` variádico sin paridad.**
   S2 emite `concat(a, b, c, ...)` pero el runtime sólo declara
   `concat(CadenaSegura, CadenaSegura)`. S1 anida llamadas binarias para
   `len(args) >= 3` (`compilador/generator/emit_expressions.py`).

## Cambio

- `nucleo/generador/escaneo.syn`: segunda pasada de propagación de
  `_G_native_consts_txt` para constantes cuyo RHS es `Identificador`, tomando la
  bandera de la constante referenciada (paridad S1 `tipo_de_expr`).
- `nucleo/generador/nodos_flujo.syn`: en `gen_visitar_asignacion`, a nivel de
  módulo (`_G_scope_depth == 0`) y con `es_constante == 1`, emitir `#define`
  cuando el inicializador es `Identificador` (paridad S1
  `_es_inicializador_constante` / `visitar_constante`). El caso de prefijos
  `T_`/`NODO_`/`ERR_` se conserva.
- `nucleo/generador/expr_eval.syn`: en la rama `LlamadaFuncion`, si el nombre es
  `concat` y hay 3+ argumentos, emitir llamadas binarias anidadas de derecha a
  izquierda (misma construcción que S1).
- `nucleo/generator.syn`: regenerar el agregado del generador desde
  `nucleo/generador/*.syn` (`nucleo/_rebuild_generator.py`) para que el
  bootstrap use el emisor corregido.

## Requisitos

requisito: Manual 2 §5.1
texto: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
implementacion: las funciones públicas modificadas (`gen_escanear_constantes`,
`gen_visitar_asignacion`, `_oo_expr_a_c`) conservan sus contratos
`requiere`/`garantiza`; el cambio sólo agrega propagación de tipo y emisión C,
sin alterar la semántica de contratos.
oraculo: auditoria/oraculos/oraculo_r359_h358_2.py

requisito: Manual 6 §3.1
texto: "| `texto` | `CadenaSegura` (struct) | `texto` | Longitud + buffer |"
implementacion: `concat` sigue declarado contra el runtime C
`CadenaSegura concat(CadenaSegura, CadenaSegura)`; el emisor S2 anida las
llamadas binarias para argumentos 3+ en vez de emitir una llamada de aridad
inválida.
oraculo: auditoria/oraculos/oraculo_r359_h358_2.py

requisito: Manual 2 §8.2
texto: "Synapse utiliza un algoritmo de inferencia de tipos basado en **Hindley‑Milner** (algoritmo W)."
implementacion: la constante `MODO_DEFAULT` hereda el tipo de `MODO_ASK`
(entero) en el escáner nativo, y las constantes de módulo con inicializador no
constante se emiten como `#define` (paridad S1), evitando que el hoisting
infiera `CadenaSegura` para `modo`.
oraculo: auditoria/oraculos/oraculo_r359_h358_2.py

## Riesgos

- La segunda pasada del escáner debe ser idempotente y acotada; se ejecuta como
  máximo `_G_native_consts_count` veces y sólo copia banderas entre constantes.
- Ampliar el `#define` a cualquier constante de módulo con RHS `Identificador`
  no afecta a los literales escalares ni a las cadenas (esos conservan su
  emisión actual). Sólo hay 2 casos en el árbol (`MODO_DEFAULT`,
  `NODO_TIPO_USO`); este último ya usaba `#define` por prefijo.
- El anidamiento de `concat` cambia el orden de evaluación de argumentos al de
  S1 (derecha a izquierda), que es el comportamiento canónico del compilador.

## Criterio de cierre

- `dist/bin/synapse.exe opensyn/principal.syn -o <temp>` devuelve rc=0 y el
  binario se ejecuta.
- `auditoria/oraculos/oraculo_r359_h358_2.py` PASS.
- `build.py --skip-test` con S2==S3 byte-idéntico (bootstrap conservado).
- `python auditoria/contrastar.py --plan docs/plan_ME_r359_h358_2.md` PASS.
- `python auditoria/verificar_alineacion.py` 0 brechas.
- `python auditoria/verificar_agentes.py --validar-registro` OK.

## Fuera de alcance

- Migrar los E2E de OpenSyn a S2 (requiere modificar tests y aprobación del
  Arquitecto).
- D-1 (arenas/RC/alcance), que sigue PENDIENTE y no se toca aquí.
