# Plan ME r342 — Detección de variables no declaradas en S2 (H-R341-1)

## Objetivo
Cerrar H-R341-1: el analizador semántico nativo (S2) debe reportar una lectura
de identificador que no existe en la tabla de símbolos, con archivo, línea,
columna y mensaje, y el pipeline debe devolver rc≠0. Después se migra el wrapper
de `test_validation_loop_comportamiento.py` a S2.

## Requisitos

requisito: Manual 2 §8.1
texto: "**Pasada 3 (Cuerpos de Código y Verificación de Ownership):** Analiza sintácticamente los bloques internos de cada función, evaluando expresiones, asignaciones, llamadas y flujos de control."
implementacion: En `analizar_expr`, rama `NODO_IDENTIFICADOR`, toda lectura se resuelve con `tabla_buscar`; si el nombre no está declarado se emite `ERR_SEM_VAR_NO_DECLARADA` (pasada 3, no se adelanta a la pasada 2).
oraculo: auditoria/oraculos/oraculo_r342_var_no_declarada.py

requisito: Manual 2 §10.2
texto: "Cada error incluye: código de error, ubicación exacta (archivo, línea, columna), mensaje explicativo y, cuando sea posible, sugerencias de corrección."
implementacion: `AnalizadorSemanticoEst` incorpora `ruta_fuente`; `generar_etapa` la fija antes de `analizar`; `sem_error` imprime para este código `[Synapse] <archivo>:<linea>:<columna> - Variable '<nombre>' no declarada en este ámbito`, el formato que consume `parsear_error_compilacion`.
oraculo: auditoria/oraculos/oraculo_r342_var_no_declarada.py

requisito: Manual 2 §10.2
texto: "El compilador nunca debe detenerse en el primer error; debe continuar analizando para detectar tantos errores como sea posible."
implementacion: El diagnóstico marca `hay_error`/`codigo_error` y el análisis sigue recorriendo el cuerpo; `generar_etapa` aborta al terminar la pasada, como ya ocurre con los demás errores semánticos de S2.
oraculo: auditoria/oraculos/oraculo_r342_var_no_declarada.py

requisito: Manual 7 §6.3
texto: "**Si falla:** El compilador devuelve el error exacto (línea, columna, mensaje) a través de su salida de error estándar."
implementacion: El caso E2E de `validation_loop.syn` recibe línea 3, columna 9 y `Variable 'x' no declarada`; el bucle reconstruye el prompt y devuelve `EXITO=0` tras 3 intentos.
oraculo: auditoria/oraculos/oraculo_r342_var_no_declarada.py

criterio_cierre:
- `pytest tests/opensyn/test_validation_loop_comportamiento.py -q` verde (6 tests).
- Bootstrap S1→S2→S3 con `build.py --skip-test` y `S2==S3`.
- `verificar_harness_s2.py` sin altas (el test migrado baja el baseline).
- `contrastar --plan docs/plan_ME_r342_s2_var_no_declarada.md` PASS.
- `verificar_alineacion.py` 0 brechas.
- `pytest tests/integration/test_fase2_nativa_hm.py` sin regresión (falsos positivos de la deuda R7).

## Archivos
- `nucleo/analizador_semantico.syn` — campo de ruta, chequeo en lectura, formato S1.
- `nucleo/principal.syn` — fijar `ruta_fuente` antes de analizar.
- `tests/opensyn/test_validation_loop_comportamiento.py` — wrapper a S2 (aprobación explícita).
- `auditoria/harness_s1_baseline.txt` — baseline del ratchet tras migrar.
