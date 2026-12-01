# Plan ME r301b — Reparar la deriva de `generator.syn` respecto de sus submódulos

## Objetivo

Cerrar la brecha que dejó rojo `tests/auditoria/test_r301_generator_reconciliacion.py`
en HEAD: el combinado `nucleo/generator.syn` no era la salida de sus submódulos
`nucleo/generador/*.syn`. La causa es que los bloques r292 (H-PARIDAD-S1-S2:
campos de colección, constantes de módulo de texto, firma de `tokenizar`,
`_syn_nativo_campo_tipo_de`) se editaron **solo** en el combinado, y dos
contratos `requiere: 1 == 1` de `gen_escanear_constantes`/`gen_escanear_genericas`
se editaron **solo** en los submódulos.

Este ME hace el backport de esos bloques a los submódulos y **regenera** el
combinado con `nucleo/_rebuild_generator.py`. No cambia comportamiento: el
combinado resultante difiere de HEAD únicamente en las 4 líneas de los dos
contratos `requiere:` que antes solo vivían en los submódulos.

## Diagnóstico (verificado contra HEAD aislado)

- Rebuild de submódulos de HEAD vs `generator.syn` de HEAD: **5 inserciones /
  129 deleciones** (5/129).
- Hunks de deriva y destino del backport:
  - `expr_eval.syn`: `longitud(objeto.campo)` (~L449) y tipo de `ExprIndice` (~L755).
  - `nodos_flujo.syn`: `gen_visitar_declaracion` (~L434) y
    `gen_visitar_asignacion` (~L754).
  - `recorrido.syn` (~L204): guard de la firma especial de `tokenizar`.
  - `funciones.syn` (~L380): hoisting de constante de módulo de texto.
  - `orquestador.syn`: tipo de campo de colección (~L1055) y función
    `_syn_nativo_campo_tipo_de` (append).

## Cambios

| Archivo | Cambio |
|---|---|
| `nucleo/generador/expr_eval.syn` | Backport de los bloques r292 de `longitud` y `ExprIndice` |
| `nucleo/generador/nodos_flujo.syn` | Backport de los bloques r292 de declaración y asignación |
| `nucleo/generador/recorrido.syn` | Backport del guard de `tokenizar` |
| `nucleo/generador/funciones.syn` | Backport del hoisting de constante de texto |
| `nucleo/generador/orquestador.syn` | Backport del tipo de campo y de `_syn_nativo_campo_tipo_de` |
| `nucleo/generator.syn` | Regenerado desde los submódulos (solo +4 líneas `requiere:`) |

## Requisitos

requisito: Manual 2 §8.2
texto: "Synapse utiliza un algoritmo de inferencia de tipos basado en **Hindley‑Milner** (algoritmo W)."
implementacion: Los bloques de inferencia de tipos de campo (`_syn_nativo_campo_tipo_de`, tipos de `ExprAccesoCampo` en `longitud`/`ExprIndice`/declaración/asignación) se mueven a los submódulos y `nucleo/generator.syn` se regenera con `nucleo/_rebuild_generator.py`; el combinado queda byte-idéntico al rebuild y difiere de HEAD solo en los contratos.
oraculo: auditoria/oraculos/oraculo_r301b_reparacion_deriva_generator.py

requisito: Manual 2 §5.1
texto: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
implementacion: El backport conserva los bloques `requiere:`/`garantiza:` de los submódulos; al regenerar, el combinado incorpora los dos `requiere: 1 == 1` que solo existían en los submódulos (delta exacto de 4 líneas).
oraculo: auditoria/oraculos/oraculo_r301b_reparacion_deriva_generator.py

requisito: Manual 6 §3.1
texto: "Tanto Synapse como Syquex permiten declarar funciones de C con la palabra clave `externo`."
implementacion: El backport conserva las declaraciones `extern` del generador (`_syn_nativo_expr_tipo_c`, `_syn_nativo_campo_tipo_de`) tanto en el submódulo como en el combinado; el oráculo verifica que la función y sus marcas r292 están en ambos.
oraculo: auditoria/oraculos/oraculo_r301b_reparacion_deriva_generator.py

## Riesgos

- Regenerar `generator.syn` sin el backport era destructivo (perdía r292): por eso
  primero se insertaron los bloques en los submódulos y solo después se regeneró.
- El combinado es el que compila `principal.syn`; el delta es inerte
  (`requiere: 1 == 1`), pero aun así se corre la regresión del generador.

## Criterio de cierre

- `python nucleo/_rebuild_generator.py` deja `generator.syn` igual al rebuild.
- `git diff HEAD -- nucleo/generator.syn` muestra solo las 4 líneas `requiere:`.
- `pytest tests/auditoria/test_r301_generator_reconciliacion.py -q` 4 passed.
- `python auditoria/contrastar.py --plan docs/plan_ME_r301b_reparacion_deriva_generator.md` PASS.
- `python auditoria/verificar_alineacion.py` 0 brechas.
