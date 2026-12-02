# Plan ME r358 — Unity build del núcleo sólo para la fuente del compilador (H-R358-1)

## Objetivo

Que `synapse <archivo.syn> [-o salida]` compile **el archivo recibido**. S2 decide
hoy si debe fusionar el núcleo (`_files[]`) con un heurístico de **sufijo de
nombre**: toda ruta que termine en `/principal.syn` se trata como la fuente del
compilador. Consecuencia: un programa de usuario llamado `principal.syn` compila
a una copia byte-idéntica del compilador (rc=0, "Compilación nativa exitosa",
sin ningún error) y `opensyn/principal.syn` no puede compilarse con S2.

Segundo defecto del mismo bloque: la comparación con `_files[]` es textual, así
que una ruta **absoluta** a un módulo del compilador (`.../nucleo/lint.syn`) no
se reconoce y el módulo se compila como programa standalone (rc=2,
"Redefinicion de ...").

## Causa raíz

`nucleo/principal.syn` (bloque `_ya_incluido` de `generar_etapa`):

```c
int _ul2 = (int)strlen(_usr_norm);
if (_ul2 >= 14 && strcmp(_usr_norm + _ul2 - 14, "/principal.syn") == 0) { _ya_incluido = 1; }
```

El comentario lo justifica como "paridad pipeline.py:485", pero en S1 ese
`ruta_base.endswith("principal")` (`pipeline.py:947/952`) sólo elige el **nombre**
del artefacto de salida (`synapse_unity.c`/`synapse_bootstrap.exe`); S1 **nunca**
fusiona el núcleo: compila siempre la fuente recibida. El heurístico de S2
secuestra cualquier `principal.syn` del árbol (`opensyn/principal.syn`,
`axon_modules/<x>/principal.syn`) y de cualquier usuario.

## Cambio

- `nucleo/principal.syn`: la detección de "es la fuente del compilador" pasa a
  ser por **componente de ruta** contra cada entrada de `_files[]`:
  coincidencia exacta o sufijo precedido por `/` (ruta relativa o absoluta), con
  normalización de separadores y de prefijos `./`. Se elimina la regla
  `/principal.syn`.
- Sin cambios en `nucleo/generador/*` ni en `nucleo/generator.syn` (el bloque
  vive en el orquestador del compilador, no en el emisor C).

## Requisitos

requisito: Manual 8 §4.1
texto: "| `synapse build <archivo>` | Compila el archivo (`.syn` o `.syq`) a binario. |"
implementacion: la CLI nativa compila la fuente recibida; el unity build del
núcleo se activa sólo cuando la ruta apunta por componente a un módulo del
compilador (`nucleo/*.syn`, `std/json.syn`, `std/texto.syn`), nunca por el
nombre `principal.syn`. Un `principal.syn` de usuario u OpenSyn compila
standalone.
oraculo: auditoria/oraculos/oraculo_r358_unity_principal_s2.py

requisito: Manual 9 §6.2
texto: "La verificación del bootstrap (diff 0 bytes)."
implementacion: el bootstrap conserva el unity build para `nucleo/principal.syn`
(ruta relativa, absoluta o con `./`), de modo que S2==S3 sigue siendo
byte-idéntico; el oráculo exige la marca `[Synapse] Procesando nucleo/` en ese
caso y su ausencia en los casos de usuario/OpenSyn, y compara el artefacto
contra el compilador por SHA-256.
oraculo: auditoria/oraculos/oraculo_r358_unity_principal_s2.py

## Riesgos

- Si la detección queda demasiado laxa, el bootstrap se rompe (S2 deja de
  fusionar el núcleo y no compila su propia fuente). El oráculo cubre el caso
  positivo (bootstrap) y los negativos.
- Un usuario que coloque su programa exactamente en `.../nucleo/principal.syn`
  sigue siendo tratado como fuente del compilador: es la ruta canónica del
  bootstrap y el precio de soportar rutas absolutas.

## Criterio de cierre

- `python build.py --skip-test` OK con S2==S3 y binarios distribuidos
  refrescados desde la etapa 2.
- `python auditoria/oraculos/oraculo_r358_unity_principal_s2.py` PASS.
- `pytest tests/auditoria/test_r343_ratchet_puertas_s1.py` verde (ratchet 147,
  sin altas: este ME no toca tests).
- `python auditoria/contrastar.py --plan docs/plan_ME_r358_unity_principal_s2.md` PASS.
- `python auditoria/verificar_alineacion.py` 0 brechas.
- `python auditoria/verificar_agentes.py --validar-registro` OK.

## Fuera de alcance

Migrar los E2E de OpenSyn (`tests/auditoria/test_oraculos_eof_*.py`,
`test_eof_menu_bienvenida.py`, `test_oraculos_config_ruta.py`,
`test_oraculos_opensyn_exe.py`) a S2 exige modificar tests y la aprobación
explícita del Arquitecto. Además, con el secuestro corregido S2 ya **intenta**
compilar `opensyn/principal.syn`, pero falla por brechas de paridad reales (23
errores de gcc: `concat` variádico, coerción `entero`→`texto`, inicializador no
constante). Eso se registra como **H-R358-2** con resolución asignada a un ME de
paridad; este ME sólo elimina el secuestro por nombre y lo demuestra en el
oráculo.
