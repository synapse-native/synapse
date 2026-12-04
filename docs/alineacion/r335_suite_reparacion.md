# Expediente de alineación r335_suite_reparacion

base: HEAD  # commit sobre el que se leyó el manual
cambio_hash: 5b4bbdd988fd9dfe

> Una ancla por requisito. `estado:` CUMPLE | DESVIACION.
> CUMPLE exige `evidencia: archivo:linea` con el comentario
> `// cumple Manual X §Y` en ±3 líneas y un `oraculo:` ejecutable.
> DESVIACION exige `correccion: archivo:linea-linea` que toque el diff
> (o `decision: D-xxx` ratificada en la bitácora).


## nucleo/actualizador.syn
- manual: 9
  seccion: 3.1
  cita: "`--check`: solo verifica si hay actualizaciones disponibles, sin instalarlas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/actualizador.syn:2
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

- manual: 9
  seccion: 3.2
  cita: "**Verificación de versión**: Consulta el endpoint de versiones en GitHub Releases (o Axon Hub)."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/actualizador.syn:3
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/actualizador.syn:4
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

## nucleo/lifetimes.syn
- manual: 4
  seccion: 4.2
  cita: "Una referencia débil (`débil<T>`) no incrementa el contador de referencias."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/lifetimes.syn:3
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/lifetimes.syn:4
  oraculo: tests/auditoria/test_r304_sbom_determinista.py
## nucleo/lsp_v3.syn
- manual: 8
  seccion: 1.1
  cita: "Soporta Synapse (`.syn`) y Syquex (`.syq`) de forma transparente."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/lsp_v3.syn:2
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/lsp_v3.syn:363
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

## nucleo/principal.syn
- manual: 9
  seccion: 6.2
  cita: "La verificación del bootstrap (diff 0 bytes)."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/principal.syn:33
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

- manual: 8
  seccion: 4.1
  cita: "| `synapse lsp` | Inicia el servidor LSP (normalmente usado por la extensión). |"
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/principal.syn:33
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

- manual: 8
  seccion: 4.2
  cita: "| `--safe` | Activa verificación formal (ATP). |"
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/principal.syn:72
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

- manual: 8
  seccion: 3.1
  cita: "Synapse/Syquex incluye un debugger nativo que soporta **time‑travel debugging** (grabación y reproducción de la ejecución) y **breakpoints reversibles** (retroceder la ejecución)."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/principal.syn:1392
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

- manual: 8
  seccion: 3.4
  cita: "El CLI unificado (`synapse`) incluye comandos para depuración:"
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/principal.syn:1393
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

- manual: 2
  seccion: 1.2
  cita: "Todos los archivos fuente deben estar codificados en **UTF‑8 sin BOM**."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/principal.syn:2
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/principal.syn:56
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

## runtime/core/debug.c
- manual: 2
  seccion: 1.2
  cita: "Todos los archivos fuente deben estar codificados en **UTF‑8 sin BOM**."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: runtime/core/debug.c:1
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

- manual: 9
  seccion: 6.1
  cita: "□ **Sanitizadores**: ASan/UBSan/TSan no reportan errores (en los targets que lo soportan)."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: runtime/core/debug.c:84
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

## runtime/core/debug.h
- manual: 8
  seccion: 3.4
  cita: "El CLI unificado (`synapse`) incluye comandos para depuración:"
  tipo: comportamiento
  estado: CUMPLE
  evidencia: runtime/core/debug.h:58
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

## std/modelo.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: std/modelo.syn:2
  oraculo: tests/auditoria/test_r304_sbom_determinista.py


## std/simd.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: std/simd.syn:2
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

## std/tensor.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: std/tensor.syn:2
  oraculo: tests/auditoria/test_r304_sbom_determinista.py

## runtime/core/io.c
- manual: 9
  seccion: 6.1
  cita: "**Compilación sin errores**: todos los targets (Windows, Linux, macOS, WASM) compilan sin errores ni warnings."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: runtime/core/io.c:1
  oraculo: tests/integration/test_modularizacion_adv_10.py

- manual: 5
  seccion: 2.6
  cita: "**Flujo de creación de una fibra:**"
  tipo: comportamiento
  estado: CUMPLE
  evidencia: runtime/core/io.c:2
  oraculo: tests/integration/test_modularizacion_adv_10.py

## nucleo/detect_hardware.h
- manual: 9
  seccion: 5.7
  cita: "Estas funciones están implementadas mediante FFI a llamadas del sistema operativo."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/detect_hardware.h:3
  oraculo: tests/opensyn/test_detect_hardware.py

- manual: 2
  seccion: 1.3
  cita: "**Comentarios de línea:** comienzan con `//` y se extienden hasta el final de la línea."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/detect_hardware.h:4
  oraculo: tests/opensyn/test_detect_hardware.py
