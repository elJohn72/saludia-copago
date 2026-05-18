"""Generación de reporte exportable."""

from __future__ import annotations

from src.agent.orchestrator import AgentResponse


def build_report(
    response: AgentResponse,
    paciente: str,
    poliza: str,
    sintomas: str,
) -> str:
    r = response.copay_result
    if not r:
        return ""

    lines = [
        "# Estimación de Copago — SaludIA",
        "",
        f"**Paciente:** {paciente}",
        f"**Póliza:** {poliza}",
        f"**Plan:** {r.plan_nombre}",
        f"**Fecha estimación:** generada al momento de la consulta",
        "",
        "## Síntomas reportados",
        sintomas,
        "",
        "## Resultado del agente",
        f"- **Especialidad sugerida:** {r.especialidad_nombre}",
        f"- **Urgencia:** {response.urgency}",
        f"- **Tipo de visita:** {r.tipo_servicio}",
        f"- **Copago estimado (paciente):** ${r.copago:.2f} USD",
        f"- **Consulta de referencia:** ${r.costo_consulta_estimado:.2f} USD",
        f"- **Cobertura aseguradora:** {r.cobertura_porcentaje}% (~${r.aseguradora_cubre:.2f})",
        f"- **Deducible restante:** ${r.deducible_restante:.2f} / ${r.deducible_anual:.2f} USD",
        "",
        "## Hospital recomendado en red",
    ]

    if response.hospitals:
        top = response.hospitals[0]
        lines.extend([
            f"**{top.nombre}** — {top.ciudad}",
            f"- Costo total estimado: ${top.costo_total:.2f} USD",
            f"- Calificación: {top.calificacion}/5",
            f"- Tiempo de espera aprox.: {top.tiempo_espera_h}h",
            f"- Ahorro vs opción más cara: ${top.ahorro_vs_mas_caro:.2f} USD",
            "",
            "### Alternativas en red",
        ])
        for h in response.hospitals[1:4]:
            lines.append(
                f"- {h.nombre} ({h.ciudad}): ${h.costo_total:.2f} USD"
            )

    if response.guide:
        lines.extend(["", "## Documentos a llevar"])
        lines.extend([f"- {d}" for d in response.guide.documentos])
        lines.extend(["", "## Recomendaciones"])
        lines.extend([f"- {c}" for c in response.guide.consejos])

    if response.service_comparison:
        c = response.service_comparison
        lines.extend([
            "",
            "## Comparativa tipo de visita",
            f"- Ambulatorio: ${c.ambulatorio:.2f} USD",
            f"- Emergencia: ${c.emergencia:.2f} USD",
            f"- Ahorro eligiendo ambulatorio (si aplica): ${c.ahorro_si_ambulatorio:.2f} USD",
        ])

    lines.extend([
        "",
        "---",
        "*Estimación generada por SaludIA · Válida al momento de la consulta.*",
        "*Los montos se calculan según tu plan contratado y la red hospitalaria afiliada.*",
    ])
    return "\n".join(lines)
