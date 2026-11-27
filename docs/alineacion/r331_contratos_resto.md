# Expediente de alineación r331_contratos_resto

base: HEAD  # commit sobre el que se leyó el manual
cambio_hash: 1ebfa6d8e498abd4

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
  evidencia: nucleo/actualizador.syn:1
  oraculo: auditoria/verificar_contratos.py

- manual: 9
  seccion: 3.2
  cita: "**Verificación de versión**: Consulta el endpoint de versiones en GitHub Releases (o Axon Hub)."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/actualizador.syn:1
  oraculo: auditoria/verificar_contratos.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/actualizador.syn:1
  oraculo: auditoria/verificar_contratos.py

## nucleo/analizador_semantico.syn
- manual: 2
  seccion: 4.2
  cita: "**Regla Semántica:** El uso de estos tipos exige de manera obligatoria la instrucción de control `coincidir`."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/analizador_semantico.syn:1
  oraculo: auditoria/verificar_contratos.py

- manual: 2
  seccion: 8.1
  cita: "**Pasada 2 (Firmas de Funciones):** Analiza las cabeceras de todas las funciones, validando los tipos de los parámetros, los tipos de retorno y los contratos lógicos (`requiere`/`garantiza`)."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/analizador_semantico.syn:1
  oraculo: auditoria/verificar_contratos.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/analizador_semantico.syn:1
  oraculo: auditoria/verificar_contratos.py

## nucleo/cache.syn
- manual: 9
  seccion: 6.2
  cita: "La verificación del bootstrap (diff 0 bytes)."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/cache.syn:1
  oraculo: auditoria/verificar_contratos.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/cache.syn:1
  oraculo: auditoria/verificar_contratos.py

## nucleo/generador/escaneo.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/generador/escaneo.syn:1
  oraculo: auditoria/verificar_contratos.py

## nucleo/generador/monomorfizacion.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/generador/monomorfizacion.syn:1
  oraculo: auditoria/verificar_contratos.py

## nucleo/generator_pgo.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/generator_pgo.syn:1
  oraculo: auditoria/verificar_contratos.py

## nucleo/lifetimes.syn
- manual: 4
  seccion: 4.4
  cita: "Si se detecta un ciclo, el compilador sugiere usar `débil` o una arena de componente."
  tipo: comportamiento
  estado: DESVIACION
  evidencia: nucleo/lifetimes.syn:2
  correccion: nucleo/lifetimes.syn:100-101
  oraculo: auditoria/verificar_contratos.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalua antes de la primera instruccion del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/lifetimes.syn:1
  oraculo: auditoria/verificar_contratos.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/lifetimes.syn:1
  oraculo: auditoria/verificar_contratos.py

## nucleo/parser.syn
- manual: 2
  seccion: 2
  cita: "La gramática de Synapse se define mediante una notación EBNF extendida."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/parser.syn:1
  oraculo: auditoria/verificar_contratos.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/parser.syn:1
  oraculo: auditoria/verificar_contratos.py

## nucleo/parser_base.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/parser_base.syn:1
  oraculo: auditoria/verificar_contratos.py

## nucleo/parser_canales.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/parser_canales.syn:1
  oraculo: auditoria/verificar_contratos.py

## nucleo/parser_declaraciones.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/parser_declaraciones.syn:1
  oraculo: auditoria/verificar_contratos.py

## nucleo/parser_expr.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/parser_expr.syn:1
  oraculo: auditoria/verificar_contratos.py

## nucleo/parser_sentencias.syn
- manual: 2
  seccion: 1.3
  cita: "Synapse soporta dos estilos de comentarios:"
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/parser_sentencias.syn:1
  oraculo: auditoria/verificar_contratos.py

- manual: 5
  seccion: 3.6
  cita: "Cuando se cierra un canal (`cerrar()`), los receptores que intenten recibir obtienen un `Resultado<T, Error>` que indica cierre."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/parser_sentencias.syn:1
  oraculo: auditoria/verificar_contratos.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/parser_sentencias.syn:1
  oraculo: auditoria/verificar_contratos.py

## nucleo/parser_stmt.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/parser_stmt.syn:1
  oraculo: auditoria/verificar_contratos.py

## std/ai.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: std/ai.syn:1
  oraculo: auditoria/verificar_contratos.py

## std/atp_engine.syn
- manual: 2
  seccion: 4.1
  cita: "| Tipo Sintáctico | Semántica | Tamaño (ABI) | Notas |"
  tipo: comportamiento
  estado: CUMPLE
  evidencia: std/atp_engine.syn:1
  oraculo: auditoria/verificar_contratos.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: std/atp_engine.syn:1
  oraculo: auditoria/verificar_contratos.py

## std/dist_orchestrator.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: std/dist_orchestrator.syn:1
  oraculo: auditoria/verificar_contratos.py

## std/federated.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalua antes de la primera instruccion del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: std/federated.syn:1
  oraculo: auditoria/verificar_contratos.py

## std/modelo.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalua antes de la primera instruccion del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: std/modelo.syn:1
  oraculo: auditoria/verificar_contratos.py

## std/net.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: std/net.syn:1
  oraculo: auditoria/verificar_contratos.py

## std/proof_bridge.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: std/proof_bridge.syn:1
  oraculo: auditoria/verificar_contratos.py

## std/quantum.syn
- manual: 9
  seccion: 6.2
  cita: "La verificación del bootstrap (diff 0 bytes)."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: std/quantum.syn:2
  oraculo: auditoria/verificar_contratos.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalua antes de la primera instruccion del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: std/quantum.syn:1
  oraculo: auditoria/verificar_contratos.py

## std/surface_code.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalua antes de la primera instruccion del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: std/surface_code.syn:1
  oraculo: auditoria/verificar_contratos.py

## std/tensor.syn
- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: std/tensor.syn:1
  oraculo: auditoria/verificar_contratos.py

