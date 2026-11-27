# cumple Manual 9 §6.2: el harness debe ejecutar el compilador nativo (S2) por
# defecto y permitir S1 sólo para comparación explícita.
"""Regresión r291: congelamiento de S1 y fixture canónico del harness."""
from __future__ import annotations

import os
from pathlib import Path

from conftest import resolver_compilador_canonico

RAIZ = Path(__file__).resolve().parents[2]


def test_por_defecto_resuelve_s2(monkeypatch):
    monkeypatch.delenv("SYNAPSE_COMPILADOR", raising=False)
    comando = resolver_compilador_canonico()
    assert comando, "el repo debe tener un binario S2 para el harness"
    assert comando[0].endswith(("synapse.exe", "synapse_stage2.exe"))
    assert os.path.isfile(comando[0])


def test_s1_solo_por_variable_explicita(monkeypatch):
    monkeypatch.setenv("SYNAPSE_COMPILADOR", "S1")
    comando = resolver_compilador_canonico()
    assert len(comando) == 2
    assert comando[0].endswith(("python.exe", "python"))
    assert comando[1].endswith("main.py")


def test_fixture_de_sesion_entrega_comando(compilador_canonico):
    assert isinstance(compilador_canonico, list)
    assert compilador_canonico
