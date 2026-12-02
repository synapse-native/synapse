# Verificación ME r358 — Unity build del núcleo sólo para la fuente del compilador

**Fecha:** 2026-12-02
**Alcance:** `nucleo/principal.syn`
**Cierra:** H-R358-1 (nuevo)
**Registra:** H-R358-2

## Cumplimiento

- Manual 8 §4.1 — "| `synapse build <archivo>` | Compila el archivo (`.syn` o `.syq`) a binario. |": **CUMPLE**. La CLI nativa compila la fuente recibida; el unity build del núcleo se decide por componente de ruta contra `_files[]` (exacta, relativa o absoluta) y ya no por terminar en `/principal.syn`. Evidencia: `nucleo/principal.syn:124`.
- Manual 9 §6.2 — "La verificación del bootstrap (diff 0 bytes).": **CUMPLE**. `nucleo/principal.syn` sigue disparando el unity build (también con ruta absoluta o prefijo `./`) y `build.py --skip-test` da S2==S3 byte-idéntico; el oráculo compara el artefacto del bootstrap contra el compilador por SHA-256. Evidencia: `nucleo/principal.syn:130`.

Oráculo: `auditoria/oraculos/oraculo_r358_unity_principal_s2.py`.

## Causa raíz

`generar_etapa` decidía "la ruta es mi propia fuente" con un sufijo de **nombre**:

```c
if (_ul2 >= 14 && strcmp(_usr_norm + _ul2 - 14, "/principal.syn") == 0) { _ya_incluido = 1; }
```

El comentario lo atribuía a `pipeline.py:485`, pero en S1 ese
`ruta_base.endswith("principal")` (`pipeline.py:947/952`) sólo elige el **nombre**
del artefacto (`synapse_unity.c`/`synapse_bootstrap.exe`): S1 nunca fusiona el
núcleo. Con esa regla, cualquier programa llamado `principal.syn` se compilaba
como el compilador (rc=0, "Compilación nativa exitosa", binario
byte-idéntico), y `opensyn/principal.syn` no podía compilarse con S2.

Segundo defecto del mismo bloque: la comparación con `_files[]` era textual, así
que un módulo del compilador con ruta **absoluta** (`.../nucleo/lint.syn`) no se
reconocía y se compilaba standalone (rc=2, "Redefinicion de ...").

## Cambio

- `nucleo/principal.syn`: normalización de separadores y de prefijos `./`; la
  detección recorre `_files[]` y acepta coincidencia exacta o sufijo precedido
  por `/`. Se elimina la regla `/principal.syn`.

## Mediciones

| Chequeo | Resultado |
|---|---|
| `build.py --skip-test` | `S2==S3 sha 7b2505337795` (2.151.689 B) |
| Binarios distribuidos | `synapse.exe` y `dist/bin/synapse.exe` refrescados desde la etapa 2 (`7b2505337795`) |
| `oraculo_r358_unity_principal_s2.py` | PASS (39,43 s): usuario, OpenSyn, módulo absoluto y bootstrap |
| Antes del fix: hello-world `principal.syn` | copia byte-idéntica del compilador (`f39cf988fb65`), sin error |
| Después: hello-world `principal.syn` | compila standalone, imprime `hola r358`, hash propio |
| Antes: `nucleo/lint.syn` con ruta absoluta | rc=2, "Redefinicion" (sin unity build) |
| Después: `nucleo/lint.syn` con ruta absoluta | unity build (29 módulos), rc=0 |
| `verificar_harness_s2.py` | 147 (`main.py=74`, `pipeline.py=42`, `compilar_texto=44`), sin altas |

## Hallazgo H-R358-2 (abierto, resolución asignada)

Con el secuestro corregido, S2 **intenta** compilar `opensyn/principal.syn` y
falla por brechas de paridad reales, no por el nombre: 23 errores de gcc en 5
clases —

1. `concat` con 3 y 4 argumentos (S2 sólo declara `concat(a, b)`): 3 casos.
2. Asignación `modo = MODO_ORCHESTRATOR` (entero) a una variable `texto`: 9
   "incompatible types ... from int64_t".
3. `nombre_modo`, `herramienta_permitida`, `consultar_agente`, `tui_comando`,
   `tui_agente` reciben argumentos con el tipo C equivocado (4 + 2 + 1 + 2 + 1).
4. `initializer element is not constant` en una constante de módulo (1).

**Resolución asignada:** ME de paridad S2 para variádicos de `concat`
(Manual 2 §4.1/§5.1) y coerción `entero`→`texto` en argumentos y asignaciones,
con oráculo que compile `opensyn/principal.syn` completo. Hasta entonces los E2E
de OpenSyn siguen con S1 (deuda congelada del ratchet, no migrable).
