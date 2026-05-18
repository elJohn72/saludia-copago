import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.domain.copay_engine import CopayEngine


def test_plan_oro_ambulatorio_traumatologia():
    engine = CopayEngine()
    result = engine.calcular("plan_oro", "ambulatorio", "traumatologia")
    assert result.copago == 25
    assert result.cobertura_porcentaje == 90
    assert result.deducible_restante == 120
    assert result.costo_consulta_estimado == 95


def test_plan_basico_emergencia_mayor():
    engine = CopayEngine()
    amb = engine.calcular("plan_basico", "ambulatorio", "cardiologia")
    emg = engine.calcular("plan_basico", "emergencia", "cardiologia")
    assert emg.copago > amb.copago


def test_hospital_metropolitano_primero_traumatologia():
    engine = CopayEngine()
    hospitals = engine.recomendar("traumatologia", 25.0)
    assert hospitals[0].nombre == "Hospital Metropolitano"


def test_hospital_mas_barato_primero():
    engine = CopayEngine()
    hospitals = engine.recomendar("traumatologia", 25.0)
    assert len(hospitals) > 0
    assert hospitals[0].ranking == 1
    costs = [h.costo_total for h in hospitals]
    assert costs == sorted(costs)
    assert hospitals[0].ahorro_vs_mas_caro >= 0


def test_detect_rodilla_traumatologia():
    engine = CopayEngine()
    assert engine.detect_specialty_keywords("me duele la rodilla") == "traumatologia"


def test_detect_cabeza_neurologia():
    engine = CopayEngine()
    assert engine.detect_specialty_keywords("tengo dolor de cabeza") == "neurologia"


def test_urgency_pecho():
    engine = CopayEngine()
    assert engine.detect_urgency("siento presión en el pecho") in ("media", "alta")


def test_policy_lookup():
    engine = CopayEngine()
    policy = engine.get_policy("POL-2024-001")
    assert policy is not None
    assert policy["plan_id"] == "plan_oro"


def test_compare_all_plans():
    engine = CopayEngine()
    rows = engine.compare_all_plans("traumatologia", "ambulatorio")
    assert len(rows) == 3
    assert rows[0].copago <= rows[-1].copago


def test_hospitals_for_map():
    engine = CopayEngine()
    points = engine.hospitals_for_map("traumatologia", 25.0)
    assert len(points) > 0
    assert "lat" in points[0] and "lon" in points[0]
