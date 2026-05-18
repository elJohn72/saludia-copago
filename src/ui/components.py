"""Componentes UI reutilizables."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.agent.orchestrator import AgentResponse, AgentStep
from src.domain.copay_engine import CopayEngine


def render_agent_timeline(steps: list[AgentStep]) -> None:
    st.markdown("**Flujo del agente**")
    for step in steps:
        icon = "✅" if step.estado == "ok" else "⚠️"
        st.markdown(
            f"<small>{icon} **{step.paso}** — {step.detalle}</small>",
            unsafe_allow_html=True,
        )


def render_copay_split_chart(result) -> None:
    df = pd.DataFrame({
        "Parte": ["Tú (copago)", "Aseguradora (est.)"],
        "USD": [result.copago, result.aseguradora_cubre],
    }).set_index("Parte")
    st.markdown("**Distribución estimada del costo**")
    st.bar_chart(df, color="#0d9488")


def render_plan_comparison_table(rows, current_plan_id: str) -> None:
    if not rows:
        return
    data = []
    for row in rows:
        data.append({
            "Plan": row.plan_nombre + (" ★" if row.plan_id == current_plan_id else ""),
            "Copago": f"${row.copago:.0f}",
            "Cobertura": f"{row.cobertura_porcentaje}%",
            "Desde (red)": f"${row.costo_hospital_top:.2f}",
        })
    st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)


def render_hospital_map(engine: CopayEngine, specialty_id: str, copago: float) -> None:
    points = engine.hospitals_for_map(specialty_id, copago)
    if not points:
        return
    df = pd.DataFrame(points)
    df_map = df.rename(columns={"lat": "lat", "lon": "lon"})
    st.markdown("**Mapa de red (Ecuador)**")
    st.map(df_map[["lat", "lon"]], size=20, color="#0d9488")
    st.caption("Tamaño proporcional al ranking — centros más económicos recomendados primero.")
