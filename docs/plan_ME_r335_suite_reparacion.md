# Plan ME r335 — Reparación de causas raíz de la suite

## Objetivo
Dejar la suite multiplataforma sin fallos de entorno/enlace y reparar las
anomalías de contrato, LSP, debugger y artefactos derivados.

## Requisitos

requisito: Manual 1 §3
texto: La matriz std↔runtime debe enlazar y ejecutar sin brechas.
implementacion: Se elimina la arena duplicada y se corrige el enlace POSIX de los probes.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 1 §5
texto: Observabilidad local sin telemetría.
implementacion: El CLI nativo conserva sus comandos locales y el debugger persistido.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 1 §6
texto: El bootstrap debe seguir enlazando y ser reproducible.
implementacion: Se corrigen contratos que generaban C inválido y se regeneran artefactos.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 1 §7
texto: Higiene del árbol y formato canónico del núcleo.
implementacion: Se reformatea el núcleo con synapse fmt y se elimina whitespace.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 2 §1
texto: Sintaxis y contratos válidos en todo el código.
implementacion: Se corrigen cláusulas garantiza mal indentadas y accesos a campos inexistentes.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 2 §5
texto: Contratos requiere/garantiza en funciones públicas.
implementacion: Se alinean los contratos de tensores y de los wrappers del LSP/debugger.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 2 §8
texto: Reglas de tipos y ADT.
implementacion: Se corrigen contratos que el generador traducía a campos inexistentes.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 2 §10
texto: Contratos y tipos en el frontend.
implementacion: Se mantiene la coherencia de tipos en el CLI nativo.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 2 §12
texto: Contratos obligatorios en funciones públicas nuevas.
implementacion: enviar_error_sin_id y los helpers del debugger llevan requiere/garantiza.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 4 §4
texto: Gestión de memoria y lifetimes.
implementacion: Se elimina la implementación duplicada de Arena y se conserva la canónica.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 6 §8
texto: Contratos de la frontera runtime.
implementacion: Se mantiene la API de debug y sus cabeceras sincronizadas.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 7 §2
texto: OpenSyn cierra limpiamente en EOF.
implementacion: Los E2E usan una configuración sintética y validan el cierre rc=0.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 7 §7
texto: Diagnóstico local opt-in, sin telemetría.
implementacion: El CLI conserva observabilidad local sin red.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 8 §1
texto: Protocolo LSP JSON-RPC 2.0 y capacidades.
implementacion: Se añaden errores -32601/-32600/-32700 y diagnósticos ERR_LANG_MISSING.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 8 §2
texto: Comandos IA y prompts del LSP.
implementacion: El dispatch conserva los comandos IA y responde a métodos desconocidos.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 8 §3
texto: Debugger con time-travel y CLI unificado.
implementacion: --step carga la traza persistida y falla solo si no existe.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 8 §4
texto: CLI unificado y comandos de depuración.
implementacion: Se construye synapse y nucleo/lsp.exe en CI.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 8 §5
texto: Criterios de aceptación del debugger.
implementacion: Los tests de debug enlazan solo el runtime canónico.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 9 §1
texto: Runtime autocontenido sin dependencias externas.
implementacion: El debugger usa persistencia local en .synapse.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 9 §3
texto: Entregables y contratos del actualizador.
implementacion: Se corrigen los contratos del actualizador.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 9 §6
texto: Determinismo del build y artefactos reproducibles.
implementacion: Se regeneran embedded_libs.h, SBOM y sha256.
oraculo: tests/auditoria/test_r304_sbom_determinista.py

requisito: Manual 9 §6.1
texto: **Compilación sin errores**: todos los targets (Windows, Linux, macOS, WASM) compilan sin errores ni warnings.
implementacion: runtime/core/io.c define _POSIX_C_SOURCE para declarar fileno en POSIX y nucleo/detect_hardware.h incluye stddef.h para size_t.
oraculo: tests/integration/test_modularizacion_adv_10.py

requisito: Manual 9 §5.7
texto: Estas funciones están implementadas mediante FFI a llamadas del sistema operativo.
implementacion: nucleo/detect_hardware.h expone la API FFI portable con size_t declarado.
oraculo: tests/opensyn/test_detect_hardware.py

requisito: Manual 32 §1
texto: Agente de codificación con memoria y diagnóstico local.
implementacion: El CLI mantiene observabilidad local sin telemetría.
oraculo: tests/auditoria/test_r304_sbom_determinista.py
