# Plan ME r336 — Retorno cero y rc de validación 2.4

## Objetivo
Cerrar los fallos pendientes de `tests/integration/test_fase2_nativa_hm.py`:
los errores 2.4 de ADT deben devolver rc=7 y un `retornar` sin expresión en
una función no-void debe emitir C válido con el valor cero del tipo declarado.

## Requisitos

requisito: Manual 2 §5.1
texto: El contrato y el retorno deben respetar el tipo declarado de la función.
implementacion: S1 y el generador nativo emiten `return (T){0};` cuando no hay expresión y el retorno no es void.
oraculo: tests/integration/test_fase2_nativa_hm.py

requisito: Manual 2 §8.2
texto: La aridad y la base de una instanciación de ADT se validan antes de generar código.
implementacion: La validación 2.4 nativa reporta rc=7, igual que el oráculo de aridad S1.
oraculo: tests/integration/test_fase2_nativa_hm.py

requisito: Manual 8 §4.2
texto: El modo de validación reporta la causa de la etapa con su código de salida.
implementacion: `hay_error_2_4` se mapea a rc=7 en la etapa semántica.
oraculo: tests/integration/test_fase2_nativa_hm.py

requisito: Manual 9 §6.2
texto: El bootstrap debe compilar y ser determinista byte a byte.
implementacion: Se reconstruye la cadena S1/S2/S3 y se verifica S2==S3 antes de desplegar.
oraculo: auditoria/oraculos/oraculo_r252_paridad_bootstrap.py

requisito: Manual 1 §6
texto: La regla de hierro exige paridad determinista entre etapas.
implementacion: `synapse.exe` y `dist/bin/synapse.exe` se copian de la etapa 2 verificada.
oraculo: auditoria/oraculos/oraculo_r252_paridad_bootstrap.py
