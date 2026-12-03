# Expediente de alineación r360b_ci_linux_realpath

base: HEAD  # commit sobre el que se leyó el manual
cambio_hash: d2e9766ed85edd6d

> Una ancla por requisito. `estado:` CUMPLE | DESVIACION.
> CUMPLE exige `evidencia: archivo:linea` con el comentario
> `// cumple Manual X §Y` en ±3 líneas y un `oraculo:` ejecutable.
> DESVIACION exige `correccion: archivo:linea-linea` que toque el diff
> (o `decision: D-xxx` ratificada en la bitácora).

## nucleo/principal.syn
- manual: 9
  seccion: 6.2
  cita: "La verificación del bootstrap (diff 0 bytes)."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/principal.syn:707
  oraculo: auditoria/oraculos/oraculo_r360b_ci_linux_realpath.py

- manual: 8
  seccion: 4.1
  cita: "| `synapse build <archivo>` | Compila el archivo (`.syn` o `.syq`) a binario. |"
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/principal.syn:843
  oraculo: auditoria/oraculos/oraculo_r360b_ci_linux_realpath.py

- manual: 8
  seccion: 4.2
  cita: "| `--release` | Compila en modo release (optimizaciones). |"
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/principal.syn:905
  oraculo: auditoria/oraculos/oraculo_r360b_ci_linux_realpath.py

- manual: 8
  seccion: 3.1
  cita: "Esto es posible gracias al runtime determinista y al análisis de alcance."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/principal.syn:1406
  oraculo: auditoria/oraculos/oraculo_r360b_ci_linux_realpath.py

- manual: 8
  seccion: 3.4
  cita: "El CLI unificado (`synapse`) incluye comandos para depuración:"
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/principal.syn:1407
  oraculo: auditoria/oraculos/oraculo_r360b_ci_linux_realpath.py

- manual: 2
  seccion: 1.2
  cita: "Todos los archivos fuente deben estar codificados en **UTF‑8 sin BOM**."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/principal.syn:2
  oraculo: auditoria/oraculos/oraculo_r360b_ci_linux_realpath.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/principal.syn:56
  oraculo: auditoria/oraculos/oraculo_r360b_ci_linux_realpath.py
