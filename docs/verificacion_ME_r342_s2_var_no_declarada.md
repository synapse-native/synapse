# Verificación — ME r342_s2_var_no_declarada

| requisito | verificación | resultado |
|---|---|---|
| Manual 2 §8.1 CUMPLE — pasada 3 resuelve lecturas | `analizar_expr` consulta `tabla_buscar` en `NODO_IDENTIFICADOR` y emite `ERR_SEM_VAR_NO_DECLARADA` | bootstrap S1→S2→S3 OK |
| Manual 2 §10.2 CUMPLE — archivo, línea, columna, mensaje | `ruta_fuente` + cálculo de indentación S1 en `sem_error`; salida `[Synapse] <ruta>:3:9 - Variable 'x' no declarada...` | caso E2E: línea 3, columna 9 |
| Manual 2 §10.2 CUMPLE — continuar el análisis | el diagnóstico marca `hay_error` y la pasada termina antes de abortar | 6/6 E2E |
| Manual 7 §6.3 CUMPLE — error exacto por stderr | `parsear_error_compilacion` recorre diagnósticos y descarta líneas de progreso | 6/6 E2E |

## Gates medidos

| check | resultado |
|---|---|
| `pytest tests/opensyn/test_validation_loop_comportamiento.py -q` | **6 passed** (770.55 s) |
| `pytest tests/integration/test_fase2_nativa_hm.py -q` | **112 passed** (131.28 s) |
| `build.py --skip-test` | S2==S3, diff 0 bytes (`56f1ec8f3ac3`) |
| `verificar_harness_s2.py` | 82 tests con S1, sin altas (baseline regenerado: 83→82) |
| `verificar_alineacion.py` | 0 brechas |
| `contrastar.py --plan docs/plan_ME_r342_s2_var_no_declarada.md` | PASS |

## Correcciones durante el ME

1. La columna nativa era absoluta (14); S1 reporta la columna relativa al
   inicio de la línea (9). Se calcula la indentación del fuente al emitir el
   diagnóstico, solo en la ruta de error.
2. `validation_loop` tomaba el primer `[Synapse]` del log de progreso y perdía
   línea/columna; ahora recorre marcas hasta una ubicación `archivo:L:C - msg`.
3. S2 resumía el fallo como `[Synapse] Analisis semantico fallido`; S1 usa
   `[ERROR]`. Se alineó el prefijo para que el bucle exponga `[ERROR]`.

## Alcance

H-R341-1 cerrado. `test_validation_loop_comportamiento.py` ya usa el binario S2
en su wrapper; no quedan tests de `tests/opensyn/` que invoquen S1.
