from __future__ import annotations

import json
import re
from dataclasses import dataclass

from src.agent.llm_client import get_llm
from src.agent.prompts import (
    CONVERSATION_PROMPT,
    EXTRACT_SPECIALTY_PROMPT,
    FORMAT_RESPONSE_PROMPT,
)
from src.domain.copay_engine import (
    CopayEngine,
    CopayResult,
    HospitalRecommendation,
    PlanComparisonRow,
    ServiceComparison,
    SpecialtyGuide,
)


@dataclass
class AgentStep:
    paso: str
    detalle: str
    estado: str  # ok | warn | info


@dataclass
class AgentResponse:
    chat_text: str
    copay_result: CopayResult | None
    hospitals: list[HospitalRecommendation]
    specialty_id: str | None
    urgency: str
    guide: SpecialtyGuide | None
    service_comparison: ServiceComparison | None
    extraction_reason: str
    agent_steps: list[AgentStep]
    plan_comparison: list[PlanComparisonRow]
    follow_ups: list[str]
    llm_mode: str
    agent_context: dict | None = None


class CopayAgent:
    def __init__(self, engine: CopayEngine | None = None) -> None:
        self.engine = engine or CopayEngine()
        self.llm = get_llm()

    def _llm_mode_label(self) -> str:
        if not self.llm.is_available():
            return "keywords"
        return self.llm.provider

    def _llm_extract(self, symptoms: str) -> tuple[str | None, str, str]:
        if not self.llm.is_available():
            return None, "", "baja"

        content = self.llm.complete(
            EXTRACT_SPECIALTY_PROMPT.format(symptoms=symptoms),
            temperature=0.1,
            max_tokens=200,
        )
        if not content:
            return None, "", "baja"

        try:
            match = re.search(r"\{.*\}", content, re.DOTALL)
            if match:
                data = json.loads(match.group())
                specialty_id = data.get("specialty_id", "")
                if specialty_id in self.engine.specialties:
                    return (
                        specialty_id,
                        data.get("reason", ""),
                        data.get("urgency", "baja"),
                    )
        except (json.JSONDecodeError, TypeError):
            pass
        return None, "", "baja"

    def _llm_format_response(
        self,
        symptoms: str,
        result: CopayResult,
        hospitals: list[HospitalRecommendation],
        urgency: str,
        paciente: str,
        poliza: str,
    ) -> str | None:
        if not self.llm.is_available() or not hospitals:
            return None

        return self.llm.complete(
            FORMAT_RESPONSE_PROMPT.format(
                paciente=paciente,
                plan_nombre=result.plan_nombre,
                especialidad=result.especialidad_nombre,
                urgencia=urgency,
                symptoms=symptoms,
            ),
            temperature=0.35,
            max_tokens=200,
        )

    def _fallback_response(
        self,
        symptoms: str,
        result: CopayResult,
        hospitals: list[HospitalRecommendation],
        urgency: str,
        reason: str,
    ) -> str:
        top = hospitals[0]
        tipo = "ambulatoria" if result.tipo_servicio == "ambulatorio" else "de emergencia"
        text = (
            f"**Análisis:** {reason or 'Síntomas evaluados contra red médica contratada.'}\n\n"
            f"Por tus síntomas recomendamos **{result.especialidad_nombre}** "
            f"(urgencia **{urgency}**). Con **{result.plan_nombre}**, tu copago {tipo} "
            f"es **\\${result.copago:.0f}** sobre una consulta estimada de "
            f"**\\${result.costo_consulta_estimado:.0f}** (aseguradora cubre ~{result.cobertura_porcentaje}%).\n\n"
            f"**Hospital recomendado:** {top.nombre} ({top.ciudad}) — "
            f"**\\${top.costo_total:.2f}** total · ⭐ {top.calificacion} · "
            f"~{top.tiempo_espera_h}h espera · Ahorras **\\${top.ahorro_vs_mas_caro:.2f}** vs el más caro."
        )
        if urgency in ("alta", "media"):
            text += "\n\n⚠️ **Si empeoran los síntomas, acude a emergencias de inmediato.**"
        return text

    def _build_steps(
        self,
        symptoms: str,
        specialty_id: str,
        urgency: str,
        poliza: str,
        result: CopayResult,
        hospitals: list[HospitalRecommendation],
        used_llm: bool,
    ) -> list[AgentStep]:
        top = hospitals[0].nombre if hospitals else "N/A"
        return [
            AgentStep("1. Triaje de síntomas", symptoms[:80] + ("…" if len(symptoms) > 80 else ""), "ok"),
            AgentStep("2. Clasificación IA", f"{self.engine.get_specialty_name(specialty_id)} · urgencia {urgency}", "ok"),
            AgentStep("3. Validación de póliza", f"Póliza {poliza} · {result.plan_nombre}", "ok"),
            AgentStep("4. Cálculo de copago", f"${result.copago:.0f} ({result.tipo_servicio})", "ok"),
            AgentStep("5. Ranking en red", f"{len(hospitals)} hospitales · top: {top}", "ok"),
            AgentStep(
                "6. Asistente IA",
                "Asistente inteligente activo" if used_llm else "Análisis clínico automatizado",
                "ok",
            ),
        ]

    def _follow_ups(self, urgency: str) -> list[str]:
        base = [
            "¿Cuánto pagaría en emergencia?",
            "Comparar todos los planes",
            "¿Qué documentos debo llevar?",
        ]
        if urgency in ("alta", "media"):
            base.insert(0, "¿Debo ir a emergencias ahora?")
        return base

    def _handle_follow_up(
        self, message: str, plan_id: str, tipo_servicio: str, paciente: str, poliza: str
    ) -> AgentResponse | None:
        msg = message.lower().strip()
        last = getattr(self, "_last_context", None)

        if "comparar" in msg and "plan" in msg and last:
            rows = self.engine.compare_all_plans(last["specialty_id"], last["tipo_servicio"])
            lines = ["**Comparativa de planes** (misma especialidad y tipo de visita):\n"]
            for row in rows:
                mark = " ← tu plan" if row.plan_id == plan_id else ""
                lines.append(
                    f"- **{row.plan_nombre}**: copago **\\${row.copago:.0f}** · "
                    f"cobertura {row.cobertura_porcentaje}% · "
                    f"hospital desde **\\${row.costo_hospital_top:.2f}**{mark}"
                )
            best = rows[0]
            lines.append(f"\n💡 El plan más económico en este caso sería **{best.plan_nombre}**.")
            return AgentResponse(
                chat_text="\n".join(lines),
                copay_result=last.get("result"),
                hospitals=last.get("hospitals", []),
                specialty_id=last["specialty_id"],
                urgency=last["urgency"],
                guide=last.get("guide"),
                service_comparison=last.get("comparison"),
                extraction_reason="",
                agent_steps=last.get("steps", []),
                plan_comparison=rows,
                follow_ups=self._follow_ups(last["urgency"]),
                llm_mode=last.get("llm_mode", "keywords"),
                agent_context=last,
            )

        if "emergencia" in msg and (
            "cuánto" in msg or "cuanto" in msg or "pagar" in msg or "pagaria" in msg or "pagaría" in msg
        ):
            if not last:
                return None
            emg = self.engine.calcular(plan_id, "emergencia", last["specialty_id"])
            hospitals = self.engine.recomendar(last["specialty_id"], emg.copago)
            top = hospitals[0] if hospitals else None
            text = (
                f"Si acudieras por **emergencia** con **{emg.plan_nombre}**, "
                f"tu copago sería **\\${emg.copago:.0f}** "
                f"(vs \\${last['result'].copago:.0f} ambulatorio)."
            )
            if top:
                text += f" Hospital más económico: **{top.nombre}** (\\${top.costo_total:.2f})."
            return AgentResponse(
                chat_text=text,
                copay_result=emg,
                hospitals=hospitals,
                specialty_id=last["specialty_id"],
                urgency=last["urgency"],
                guide=last.get("guide"),
                service_comparison=self.engine.compare_service_types(plan_id),
                extraction_reason="",
                agent_steps=last.get("steps", []),
                plan_comparison=last.get("plan_comparison", []),
                follow_ups=self._follow_ups(last["urgency"]),
                llm_mode=last.get("llm_mode", "keywords"),
                agent_context=last,
            )

        if "documento" in msg or "llevar" in msg:
            if not last or not last.get("guide"):
                return None
            g = last["guide"]
            docs = "\n".join(f"- ✅ {d}" for d in g.documentos)
            tips = "\n".join(f"- 💡 {t}" for t in g.consejos)
            text = f"**Documentos para tu cita:**\n{docs}\n\n**Consejos:**\n{tips}"
            return AgentResponse(
                chat_text=text,
                copay_result=last.get("result"),
                hospitals=last.get("hospitals", []),
                specialty_id=last["specialty_id"],
                urgency=last["urgency"],
                guide=g,
                service_comparison=last.get("comparison"),
                extraction_reason="",
                agent_steps=last.get("steps", []),
                plan_comparison=last.get("plan_comparison", []),
                follow_ups=self._follow_ups(last["urgency"]),
                llm_mode=last.get("llm_mode", "keywords"),
                agent_context=last,
            )

        if ("debo ir" in msg or "emergencias ahora" in msg) and last:
            if last["urgency"] == "alta":
                text = (
                    "🚨 **Recomendación:** tus síntomas sugieren **urgencia alta**. "
                    "Acude a **emergencias de inmediato** o llama al 911. "
                    "Tu copago de emergencia sería el aplicable a tu plan."
                )
            elif last["urgency"] == "media":
                text = (
                    "⚠️ **Urgencia media:** te recomendamos evaluación pronta. "
                    "Si los síntomas empeoran, ve directo a emergencias."
                )
            else:
                text = "Con urgencia **baja**, puedes agendar consulta **ambulatoria** y ahorrar en copago."
            return AgentResponse(
                chat_text=text,
                copay_result=last.get("result"),
                hospitals=last.get("hospitals", []),
                specialty_id=last["specialty_id"],
                urgency=last["urgency"],
                guide=last.get("guide"),
                service_comparison=last.get("comparison"),
                extraction_reason="",
                agent_steps=last.get("steps", []),
                plan_comparison=last.get("plan_comparison", []),
                follow_ups=self._follow_ups(last["urgency"]),
                llm_mode=last.get("llm_mode", "keywords"),
                agent_context=last,
            )
        return None

    def _is_likely_symptom_report(self, message: str) -> bool:
        triggers = (
            "duele", "dolor", "fiebre", "tos", "mareo", "presión", "presion",
            "náusea", "nausea", "vómito", "vomito", "sangr", "fractur", "golpe",
            "inflam", "ardor", "hinch", "consulta por", "síntoma", "sintoma",
            "pecho", "rodilla", "cabeza", "estómago", "estomago", "garganta",
            "alergia", "diarrea", "constip", "fatiga", "debilidad",
        )
        t = message.lower()
        return any(w in t for w in triggers)

    def _is_small_talk(self, message: str) -> bool:
        t = message.lower().strip()
        phrases = (
            "hola", "buenos", "buenas", "hey", "saludos", "gracias", "thank",
            "ok", "vale", "perfecto", "entendido", "genial", "listo", "de acuerdo",
            "muchas gracias", "adiós", "adios", "chao",
        )
        return len(t) < 60 and any(p in t for p in phrases)

    def _context_response(
        self,
        chat_text: str,
        context: dict | None,
        plan_id: str,
        llm_mode: str,
    ) -> AgentResponse:
        last = context or {}
        return AgentResponse(
            chat_text=chat_text,
            copay_result=last.get("result"),
            hospitals=last.get("hospitals", []),
            specialty_id=last.get("specialty_id"),
            urgency=last.get("urgency", "baja"),
            guide=last.get("guide"),
            service_comparison=last.get("comparison"),
            extraction_reason="",
            agent_steps=last.get("steps", []),
            plan_comparison=last.get("plan_comparison", []),
            follow_ups=self._follow_ups(last.get("urgency", "baja")) if last else [],
            llm_mode=llm_mode,
            agent_context=last or None,
        )

    def _handle_conversation(
        self,
        message: str,
        plan_id: str,
        paciente: str,
        poliza: str,
        context: dict | None,
    ) -> AgentResponse | None:
        msg = message.lower().strip()
        last = context
        llm_mode = self._llm_mode_label()

        if any(g in msg for g in ("hola", "buenos", "buenas", "hey", "saludos")):
            if last and last.get("result"):
                esp = last["result"].especialidad_nombre
                text = (
                    f"¡Hola **{paciente}**! 😊 Sigo aquí contigo sobre tu consulta de "
                    f"**{esp}**. ¿En qué más te ayudo?"
                )
            else:
                text = (
                    f"¡Hola **{paciente}**! Cuéntame cómo te sientes y revisamos "
                    f"tu copago según tu plan."
                )
            return self._context_response(text, last, plan_id, llm_mode)

        if any(g in msg for g in ("gracias", "thank", "perfecto", "genial", "entendido", "listo", "de acuerdo")):
            text = (
                "Con gusto. Si quieres comparar planes, revisar emergencia o ver qué documentos "
                "llevar a tu cita, solo pregúntame."
            )
            return self._context_response(text, last, plan_id, llm_mode)

        if last and last.get("result") and self.llm.is_available() and not self._is_likely_symptom_report(message):
            result = last["result"]
            hospital = last["hospitals"][0].nombre if last.get("hospitals") else "N/A"
            reply = self.llm.complete(
                CONVERSATION_PROMPT.format(
                    paciente=paciente,
                    poliza=poliza,
                    plan_nombre=result.plan_nombre,
                    especialidad=result.especialidad_nombre,
                    copago=result.copago,
                    hospital=hospital,
                    message=message,
                ),
                temperature=0.4,
                max_tokens=180,
            )
            if reply:
                return self._context_response(reply, last, plan_id, llm_mode)

        return None

    def process_message(
        self,
        message: str,
        plan_id: str,
        tipo_servicio: str,
        paciente: str = "Paciente",
        poliza: str = "N/A",
        context: dict | None = None,
    ) -> AgentResponse:
        self._last_context = context
        symptoms = message.strip()
        if not symptoms:
            return AgentResponse(
                chat_text="Describe tus síntomas para generar tu estimación de copago.",
                copay_result=None,
                hospitals=[],
                specialty_id=None,
                urgency="baja",
                guide=None,
                service_comparison=None,
                extraction_reason="",
                agent_steps=[],
                plan_comparison=[],
                follow_ups=[],
                llm_mode="keywords",
            )

        follow_up = self._handle_follow_up(message, plan_id, tipo_servicio, paciente, poliza)
        if follow_up:
            return follow_up

        if self._is_small_talk(message) or (
            context and not self._is_likely_symptom_report(message)
        ):
            conversational = self._handle_conversation(
                message, plan_id, paciente, poliza, context
            )
            if conversational:
                return conversational

        if not context and not self._is_likely_symptom_report(message):
            return AgentResponse(
                chat_text=(
                    "Para estimar tu copago, **cuéntame qué síntomas tienes**. "
                    "Por ejemplo: *Me duele la rodilla* o *Tengo fiebre y tos*."
                ),
                copay_result=None,
                hospitals=[],
                specialty_id=None,
                urgency="baja",
                guide=None,
                service_comparison=None,
                extraction_reason="",
                agent_steps=[],
                plan_comparison=[],
                follow_ups=[
                    "Me duele la rodilla al caminar",
                    "Tengo fiebre y tos",
                ],
                llm_mode=self._llm_mode_label(),
            )

        specialty_id, reason, llm_urgency = self._llm_extract(symptoms)
        used_llm = specialty_id is not None
        if not specialty_id:
            specialty_id = self.engine.detect_specialty_keywords(symptoms)

        keyword_urgency = self.engine.detect_urgency(symptoms)
        urgency = "alta" if keyword_urgency == "alta" or llm_urgency == "alta" else (
            "media" if keyword_urgency == "media" or llm_urgency == "media" else "baja"
        )

        result = self.engine.calcular(plan_id, tipo_servicio, specialty_id)
        hospitals = self.engine.recomendar(specialty_id, result.copago)
        guide = self.engine.get_specialty_guide(specialty_id)
        comparison = self.engine.compare_service_types(plan_id)
        plan_comparison = self.engine.compare_all_plans(specialty_id, tipo_servicio)
        llm_mode = self._llm_mode_label()

        chat_text = self._llm_format_response(
            symptoms, result, hospitals, urgency, paciente, poliza
        )
        if not chat_text:
            chat_text = self._fallback_response(
                symptoms, result, hospitals, urgency, reason
            )

        steps = self._build_steps(
            symptoms, specialty_id, urgency, poliza, result, hospitals, self.llm.is_available()
        )
        follow_ups = self._follow_ups(urgency)

        self._last_context = {
            "specialty_id": specialty_id,
            "urgency": urgency,
            "result": result,
            "hospitals": hospitals,
            "guide": guide,
            "comparison": comparison,
            "steps": steps,
            "plan_comparison": plan_comparison,
            "llm_mode": llm_mode,
            "tipo_servicio": tipo_servicio,
        }

        return AgentResponse(
            chat_text=chat_text,
            copay_result=result,
            hospitals=hospitals,
            specialty_id=specialty_id,
            urgency=urgency,
            guide=guide,
            service_comparison=comparison,
            extraction_reason=reason,
            agent_steps=steps,
            plan_comparison=plan_comparison,
            follow_ups=follow_ups,
            llm_mode=llm_mode,
            agent_context=self._last_context,
        )
