# Expediente de alineación r332_arenas_ambito

base: HEAD  # commit sobre el que se leyó el manual
cambio_hash: ba0bd9cb95063f5b

> Una ancla por requisito. `estado:` CUMPLE | DESVIACION.
> CUMPLE exige `evidencia: archivo:linea` con el comentario
> `// cumple Manual X §Y` en ±3 líneas y un `oraculo:` ejecutable.
> DESVIACION exige `correccion: archivo:linea-linea` que toque el diff
> (o `decision: D-xxx` ratificada en la bitácora).

## runtime/core/arena.c
- manual: 4
  seccion: 2.1
  cita: "Una arena es un bloque de memoria contiguo del cual se asignan objetos mediante un **bump allocator** (incremento de puntero)."
  tipo: comportamiento
  estado: DESVIACION
  evidencia: runtime/core/arena.c:1
  correccion: runtime/core/arena.c:1-1
  oraculo: auditoria/verificar_contratos.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: runtime/core/arena.c:1
  oraculo: auditoria/verificar_contratos.py

## runtime/core/arena.h
- manual: 4
  seccion: 2.1
  cita: "Una arena es un bloque de memoria contiguo del cual se asignan objetos mediante un **bump allocator** (incremento de puntero)."
  tipo: comportamiento
  estado: DESVIACION
  evidencia: runtime/core/arena.h:1
  correccion: runtime/core/arena.h:1-1
  oraculo: auditoria/verificar_contratos.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: runtime/core/arena.h:1
  oraculo: auditoria/verificar_contratos.py

## syquex/arena.syq
- manual: 4
  seccion: 2.1
  cita: "Una arena es un bloque de memoria contiguo del cual se asignan objetos mediante un **bump allocator** (incremento de puntero)."
  tipo: comportamiento
  estado: DESVIACION
  evidencia: syquex/arena.syq:1
  correccion: syquex/arena.syq:1-1
  oraculo: auditoria/verificar_contratos.py

- manual: 2
  seccion: 5.1
  cita: "**`requiere`:** Se evalúa antes de la primera instrucción del cuerpo. Todas las expresiones deben ser booleanas."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: syquex/arena.syq:1
  oraculo: auditoria/verificar_contratos.py

