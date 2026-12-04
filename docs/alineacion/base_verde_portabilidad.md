# Expediente de alineación base_verde_portabilidad

base: HEAD  # commit sobre el que se leyó el manual
cambio_hash: 7fcc63ba740bae4c

> Una ancla por requisito. `estado:` CUMPLE | DESVIACION.
> CUMPLE exige `evidencia: archivo:linea` con el comentario
> `// cumple Manual X §Y` en ≤3 líneas y un `oraculo:` ejecutable.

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
