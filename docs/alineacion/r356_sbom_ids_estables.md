# Expediente de alineación r356_sbom_ids_estables

base: HEAD  # commit sobre el que se leyó el manual
cambio_hash: 4872ef780cba8cd8

> Una ancla por requisito. `estado:` CUMPLE | DESVIACION.
> CUMPLE exige `evidencia: archivo:linea` con el comentario
> `// cumple Manual X §Y` en ±3 líneas y un `oraculo:` ejecutable.
> DESVIACION exige `correccion: archivo:linea-linea` que toque el diff
> (o `decision: D-xxx` ratificada en la bitácora).

## nucleo/sbom.py
- manual: 9
  seccion: 6.1
  cita: "**SBOM y SLSA**: generados y firmados correctamente."
  tipo: comportamiento
  estado: CUMPLE
  evidencia: nucleo/sbom.py:190
  oraculo: auditoria/oraculos/oraculo_r356_sbom_ids_estables.py
