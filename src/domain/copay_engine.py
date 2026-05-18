from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

EMERGENCY_KEYWORDS = [
    "pecho", "infarto", "no puedo respirar", "desmayo", "sangrado",
    "convulsion", "convulsión", "pérdida de conocimiento", "perdida de conocimiento",
    "dolor intenso", "accidente grave",
]


@dataclass
class CopayResult:
    especialidad_id: str
    especialidad_nombre: str
    copago: float
    cobertura_porcentaje: int
    deducible_restante: float
    deducible_anual: float
    deducible_consumido: float
    tipo_servicio: str
    plan_nombre: str
    plan_id: str
    costo_consulta_estimado: float
    aseguradora_cubre: float
    paciente_paga: float


@dataclass
class ServiceComparison:
    ambulatorio: float
    emergencia: float
    ahorro_si_ambulatorio: float


@dataclass
class HospitalRecommendation:
    hospital_id: str
    nombre: str
    ciudad: str
    costo_total: float
    ranking: int
    calificacion: float
    tiempo_espera_h: float
    distancia_km: float
    ahorro_vs_mas_caro: float


@dataclass
class SpecialtyGuide:
    documentos: list[str]
    consejos: list[str]


@dataclass
class PlanComparisonRow:
    plan_id: str
    plan_nombre: str
    copago: float
    cobertura_porcentaje: int
    costo_hospital_top: float


class CopayEngine:
    def __init__(self, data_dir: Path | None = None) -> None:
        base = data_dir or DATA_DIR
        self.plans = self._load_json(base / "insurance_plans.json")
        self.hospitals = self._load_json(base / "hospitals.json")
        self.specialties = self._load_json(base / "specialties.json")
        self.guides = self._load_json(base / "specialty_guides.json")
        self.policies = self._load_json(base / "policies.json")

    @staticmethod
    def _load_json(path: Path) -> dict | list:
        with path.open(encoding="utf-8") as f:
            return json.load(f)

    def detect_urgency(self, text: str) -> str:
        normalized = text.lower()
        hits = sum(1 for kw in EMERGENCY_KEYWORDS if kw in normalized)
        if hits >= 2:
            return "alta"
        if hits == 1:
            return "media"
        return "baja"

    def detect_specialty_keywords(self, text: str) -> str:
        normalized = text.lower()
        best_id = "medicina_general"
        best_score = 0

        for specialty_id, info in self.specialties.items():
            score = sum(1 for kw in info["keywords"] if kw in normalized)
            if score > best_score:
                best_score = score
                best_id = specialty_id

        return best_id

    def get_specialty_name(self, specialty_id: str) -> str:
        return self.specialties.get(specialty_id, {}).get("nombre", specialty_id)

    def get_plan_name(self, plan_id: str) -> str:
        return self.plans.get(plan_id, {}).get("nombre", plan_id)

    def get_specialty_guide(self, specialty_id: str) -> SpecialtyGuide:
        guide = self.guides.get(specialty_id, self.guides["medicina_general"])
        return SpecialtyGuide(
            documentos=guide["documentos"],
            consejos=guide["consejos"],
        )

    def get_policy(self, policy_number: str) -> dict | None:
        return self.policies.get(policy_number)

    def compare_service_types(self, plan_id: str) -> ServiceComparison:
        plan = self.plans.get(plan_id, self.plans["plan_oro"])
        amb = float(plan["copago_ambulatorio"])
        emg = float(plan["copago_emergencia"])
        return ServiceComparison(
            ambulatorio=amb,
            emergencia=emg,
            ahorro_si_ambulatorio=round(emg - amb, 2),
        )

    def calcular(self, plan_id: str, tipo_servicio: str, specialty_id: str) -> CopayResult:
        plan = self.plans.get(plan_id, self.plans["plan_oro"])
        guide = self.guides.get(specialty_id, self.guides["medicina_general"])
        copago_key = f"copago_{tipo_servicio}"
        if copago_key not in plan:
            copago_key = "copago_ambulatorio"

        copago = float(plan[copago_key])
        cobertura = int(plan["cobertura_porcentaje"])
        deducible_anual = float(plan["deducible_anual"])
        deducible_consumido = float(plan["deducible_consumido"])
        deducible_restante = max(0.0, deducible_anual - deducible_consumido)
        costo_ref = float(guide["costo_consulta_ref"])
        aseguradora_cubre = round(costo_ref * (cobertura / 100), 2)

        return CopayResult(
            especialidad_id=specialty_id,
            especialidad_nombre=self.get_specialty_name(specialty_id),
            copago=copago,
            cobertura_porcentaje=cobertura,
            deducible_restante=deducible_restante,
            deducible_anual=deducible_anual,
            deducible_consumido=deducible_consumido,
            tipo_servicio=tipo_servicio,
            plan_nombre=plan["nombre"],
            plan_id=plan_id,
            costo_consulta_estimado=costo_ref,
            aseguradora_cubre=aseguradora_cubre,
            paciente_paga=copago,
        )

    def recomendar(
        self,
        specialty_id: str,
        copago: float,
    ) -> list[HospitalRecommendation]:
        candidates = [
            h for h in self.hospitals if specialty_id in h["especialidades"]
        ]
        if not candidates:
            candidates = [
                h for h in self.hospitals if "medicina_general" in h["especialidades"]
            ]

        ranked = sorted(candidates, key=lambda h: copago * h["factor_tarifa"])
        max_cost = copago * ranked[-1]["factor_tarifa"] if ranked else copago

        results: list[HospitalRecommendation] = []
        for idx, hospital in enumerate(ranked, start=1):
            costo = round(copago * hospital["factor_tarifa"], 2)
            results.append(
                HospitalRecommendation(
                    hospital_id=hospital["id"],
                    nombre=hospital["nombre"],
                    ciudad=hospital["ciudad"],
                    costo_total=costo,
                    ranking=idx,
                    calificacion=float(hospital.get("calificacion", 4.5)),
                    tiempo_espera_h=float(hospital.get("tiempo_espera_h", 2)),
                    distancia_km=float(hospital.get("distancia_km", 5)),
                    ahorro_vs_mas_caro=round(max_cost - costo, 2),
                )
            )
        return results

    def compare_all_plans(
        self, specialty_id: str, tipo_servicio: str
    ) -> list[PlanComparisonRow]:
        rows: list[PlanComparisonRow] = []
        for plan_id in self.plans:
            result = self.calcular(plan_id, tipo_servicio, specialty_id)
            hospitals = self.recomendar(specialty_id, result.copago)
            top_cost = hospitals[0].costo_total if hospitals else result.copago
            rows.append(
                PlanComparisonRow(
                    plan_id=plan_id,
                    plan_nombre=result.plan_nombre,
                    copago=result.copago,
                    cobertura_porcentaje=result.cobertura_porcentaje,
                    costo_hospital_top=top_cost,
                )
            )
        return sorted(rows, key=lambda r: r.copago)

    def hospitals_for_map(
        self, specialty_id: str, copago: float
    ) -> list[dict]:
        recs = self.recomendar(specialty_id, copago)
        lookup = {h["id"]: h for h in self.hospitals}
        points = []
        for rec in recs[:5]:
            raw = lookup.get(rec.hospital_id, {})
            points.append({
                "nombre": rec.nombre,
                "lat": raw.get("lat", -0.18),
                "lon": raw.get("lon", -78.47),
                "costo": rec.costo_total,
                "rank": rec.ranking,
            })
        return points

    def list_plan_options(self) -> dict[str, str]:
        return {plan_id: info["nombre"] for plan_id, info in self.plans.items()}

    def list_policies(self) -> dict[str, str]:
        return {
            num: f"{info['titular']} — {self.get_plan_name(info['plan_id'])}"
            for num, info in self.policies.items()
        }
