# Verificación ME r359 — Paridad S2 para compilar `opensyn/principal.syn`

**Fecha:** 2026-12-02
**Alcance:** `nucleo/generador/escaneo.syn`,
`nucleo/generador/nodos_flujo.syn`, `nucleo/generador/expr_eval.syn`,
`nucleo/generator.syn` (regenerado)
**Cierra:** H-R358-2

## Cumplimiento

- Manual 2 §5.1 — "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas.": **CUMPLE**. Las funciones públicas modificadas conservan sus contratos `requiere`/`garantiza` booleanos (`gen_escanear_constantes`, `gen_visitar_asignacion`, `_oo_expr_a_c`). Evidencia: `nucleo/generador/escaneo.syn:23`, `nucleo/generador/nodos_flujo.syn:785`, `nucleo/generador/expr_eval.syn:558`.
- Manual 6 §3.1 — "Tanto Synapse como Syquex permiten declarar funciones de C con la palabra clave `externo`.": **CUMPLE**. `concat` sigue declarado contra el runtime C como `CadenaSegura concat(CadenaSegura, CadenaSegura)`; el emisor S2 anida las llamadas binarias para 3+ argumentos en vez de emitir una aridad inválida. Evidencia: `nucleo/generador/expr_eval.syn:559`.
- Manual 2 §8.2 — "Synapse utiliza un algoritmo de inferencia de tipos basado en **Hindley–Milner** (algoritmo W).": **CUMPLE**. `MODO_DEFAULT = MODO_ASK` hereda el tipo entero de `MODO_ASK` en el escáner nativo, y las constantes de módulo con inicializador no constante se emiten como `#define` (paridad S1), evitando que el hoisting infiera `CadenaSegura` para `modo`. Evidencia: `nucleo/generador/escaneo.syn:63`, `nucleo/generador/nodos_flujo.syn:818`, `nucleo/generator.syn:3423`.

Oráculo: `auditoria/oraculos/oraculo_r359_h358_2.py`.

## Causa raíz

1. **Constante de módulo con inicializador no constante.** S2 emitía
   `int64_t MODO_DEFAULT = MODO_ASK;` a nivel de archivo; en C un global sólo
   admite inicializadores constantes y `MODO_ASK` es otra variable global
   (`initializer element is not constant`). S1 ya emite `#define` para
   inicializadores no constantes.
2. **El escáner de constantes no heredaba el tipo de un identificador.** Toda
   constante se marcaba como texto salvo que el RHS fuera un literal escalar;
   `MODO_DEFAULT = MODO_ASK` quedaba como texto y el hoisting declaraba
   `CadenaSegura modo`, produciendo 19 errores de tipos en las llamadas que
   reciben `modo` entero.
3. **`concat` variádico sin paridad.** S2 emitía `concat(a, b, c, ...)` pero el
   runtime sólo declara `concat(CadenaSegura, CadenaSegura)`; S1 anida llamadas
   binarias para `len(args) >= 3`.

## Cambio

- `nucleo/generador/escaneo.syn`: segunda pasada que propaga
  `_G_native_consts_txt` para constantes con RHS `Identificador`, tomando la
  bandera de la constante referenciada (paridad S1 `tipo_de_expr`).
- `nucleo/generador/nodos_flujo.syn`: en `gen_visitar_asignacion`, a nivel de
  módulo (`_G_scope_depth == 0`) y con `es_constante == 1`, emitir `#define`
  cuando el inicializador es `Identificador` (paridad S1
  `_es_inicializador_constante` / `visitar_constante`).
- `nucleo/generador/expr_eval.syn`: en la rama `LlamadaFuncion`, si el nombre es
  `concat` y hay 3+ argumentos, emitir llamadas binarias anidadas de derecha a
  izquierda.
- `nucleo/generator.syn`: regenerado desde `nucleo/generador/*.syn` con
  `nucleo/_rebuild_generator.py`.

## Mediciones

| Chequeo | Resultado |
|---|---|
| `build.py --skip-test` | `S2==S3 sha 7bb77a737916` (2.152.713 B) |
| Binarios distribuidos | `synapse.exe` y `dist/bin/synapse.exe` refrescados desde la etapa 2 (`7bb77a737916`) |
| `oraculo_r359_h358_2.py` | PASS: OpenSyn compila; `MODO_DEFAULT` es `#define`; `modo` en `chat_tui`/`modo_oraculo` es `int64_t`; sin `concat` con 3+ argumentos |
| `pytest` generador/bootstrap/modos | **127 passed** (19,70 s) |
| `contrastar.py --plan docs/plan_ME_r359_h358_2.md` | PASS 3/3 |
| `verificar_alineacion.py` | 0 brechas |
| `alineacion.py --verificar --me r359_h358_2` | OK; evidencia `auditoria/evidencia/c4b8a8b4cc2b38ee.json` |
| `verificar_agentes.py --validar-registro` | OK |

## Nota de alcance

No se modificó ningún test existente. El oráculo distingue el `modo` hoisteado de
`chat_tui`/`modo_oraculo` del `modo` parámetro de texto de otras funciones
(`abrir`, `guardar_modo_config`, etc.), y valida el anidamiento de `concat`
ignorando las comas internas de los compound literals `CadenaSegura`.
