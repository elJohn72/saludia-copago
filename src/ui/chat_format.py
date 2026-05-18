"""Respuestas estructuradas del chat SaludIA."""

from __future__ import annotations

from src.agent.orchestrator import AgentResponse


def build_structured_reply(response: AgentResponse) -> str:
    """Bloque con especialidad, copago exacto y hospital recomendado."""
    r = response.copay_result
    if not r or not response.hospitals:
        return response.chat_text

    top = response.hospitals[0]
    tipo = "Ambulatorio" if r.tipo_servicio == "ambulatorio" else "Emergencia"
    alternativas = ""
    if len(response.hospitals) > 1:
        alts = ", ".join(
            f"{h.nombre} (\\${h.costo_total:.2f})" for h in response.hospitals[1:3]
        )
        alternativas = f"\n**Otras opciones en red:** {alts}"

    bloque = f"""
---
### 📋 Tu estimación de copago

| Campo | Valor |
|-------|-------|
| **Especialidad sugerida** | {r.especialidad_nombre} |
| **Copago exacto** | **\\${r.copago:.2f} USD** |
| **Plan / visita** | {r.plan_nombre} · {tipo} |
| **Cobertura** | {r.cobertura_porcentaje}% |
| **Deducible restante** | \\${r.deducible_restante:.2f} USD |
| **Hospital más económico** | **{top.nombre}** ({top.ciudad}) — **\\${top.costo_total:.2f} USD** |
{alternativas}
---
"""
    return f"{response.chat_text.strip()}\n\n{bloque}"


def build_greeting(paciente: str, plan_nombre: str, poliza: str) -> str:
    return (
        f"¡Hola **{paciente}**! 👋 Soy **SaludIA**, tu asistente de copago y cobertura.\n\n"
        f"Identifiqué tu póliza **{poliza}** con **{plan_nombre}**.\n\n"
        "**Cuéntame cómo te sientes** y te indicaré:\n"
        "1. Especialidad recomendada\n"
        "2. **Copago exacto** según tu plan\n"
        "3. **Centro en red** más conveniente para ti"
    )
