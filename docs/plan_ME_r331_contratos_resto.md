# Plan ME r331 — Contratos restantes (81 funciones)

## Objetivo
Cerrar deuda de contratos (81 → 0) en parser*, generator*, std/*.

## Requisito
Manual 2 §5.1 — toda función pública requiere `requiere:` y `garantiza:`.

## Archivos
- nucleo/parser*.syn (parser, parser_base, parser_canales, parser_declaraciones, parser_expr, parser_sentencias, parser_stmt)
- nucleo/generador/*.syn (nodos_flujo, emision_c, escaneo, orquestador, frontend_nativo, funciones, monomorfizacion, recorrido)
- nucleo/generator_pgo.syn, lifetimes.syn, cache.syn
- std/modelo.syn, ai.syn, dist_orchestrator.syn, federated.syn, proof_bridge.syn, atp_engine.syn, net.syn, quantum.syn, surface_code.syn, tensor.syn

## Implementacion
Añadir `requiere:`/`garantiza:` de dominio a cada función pública pendiente, siguiendo convención del agente (verdadero/_resultado_ != nulo para punteros).

## Oraculo
- verificar_contratos.py --estricto → 0 deuda
- alineacion.py --verificar --me r331_contratos_resto → 0 brechas
- contrastar.py --plan docs/plan_ME_r331_contratos_resto.md → PASS
