"""Tests de aceptación Reto 3 hackIAthon."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.agent.orchestrator import CopayAgent
from src.ui.chat_format import build_structured_reply


def test_us1_plan_oro_rodilla_copago_25():
    agent = CopayAgent()
    r = agent.process_message(
        "me duele la rodilla al caminar",
        "plan_oro",
        "ambulatorio",
        paciente="María",
        poliza="POL-2024-001",
    )
    assert r.copay_result is not None
    assert r.copay_result.copago == 25
    assert r.copay_result.especialidad_nombre == "Traumatología"
    assert r.copay_result.cobertura_porcentaje == 90
    assert r.copay_result.deducible_restante == 120
    text = build_structured_reply(r)
    assert "Traumatología" in text
    assert "$25.00" in text
    assert "Hospital Metropolitano" in text


def test_us1_plan_basico_emergencia_mayor():
    agent = CopayAgent()
    amb = agent.process_message("presión en el pecho", "plan_basico", "ambulatorio")
    emg = agent.process_message(
        "presión en el pecho",
        "plan_basico",
        "emergencia",
        context=None,
    )
    assert emg.copay_result.copago == 80
    assert amb.copay_result.copago == 40


def test_us2_hospital_economico_en_respuesta():
    agent = CopayAgent()
    r = agent.process_message("dolor de rodilla", "plan_oro", "ambulatorio")
    assert r.hospitals[0].ranking == 1
    assert r.hospitals[0].costo_total <= r.hospitals[-1].costo_total
