# Verificación ME r301b — Reparación de la deriva de `generator.syn`

- Manual 2 §8.2 CUMPLE — `nucleo/generator.syn` es el rebuild exacto de los
  submódulos; los bloques de inferencia de tipos r292 viven en el submódulo y en
  el combinado (oráculo `oraculo_r301b_reparacion_deriva_generator.py`).
- Manual 2 §5.1 CUMPLE — el backport conserva contratos; el combinado incorpora
  los dos `requiere: 1 == 1` que solo estaban en los submódulos (delta de 4
  líneas frente a HEAD).
- Manual 6 §3.1 CUMPLE — las declaraciones `extern` del generador se preservan
  en submódulo y combinado; el oráculo verifica `_syn_nativo_campo_tipo_de`.

Evidencia: `auditoria/evidencia/<cambio_hash>.json` (generada por
`alineacion.py --verificar`).
