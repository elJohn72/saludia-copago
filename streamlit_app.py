"""SaludIA — Estimador agéntico de copago y cobertura."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from src.agent.llm_client import get_llm
from src.agent.orchestrator import CopayAgent
from src.domain.copay_engine import CopayEngine
from src.ui.chat_format import build_greeting, build_structured_reply
from src.ui.components import (
    render_agent_timeline,
    render_copay_split_chart,
    render_hospital_map,
    render_plan_comparison_table,
)
from src.ui.report import build_report
from src.ui.styles import CUSTOM_CSS

load_dotenv()

st.set_page_config(
    page_title="SaludIA — Copago y Cobertura",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

PLAN_LABELS = {
    "plan_basico": "Plan Básico",
    "plan_plus": "Plan Plus",
    "plan_oro": "Plan Oro",
}


def _init() -> None:
    st.session_state.setdefault("messages", [])
    st.session_state.setdefault("agent", CopayAgent())
    st.session_state.setdefault("agent_context", None)
    st.session_state.setdefault("last_response", None)
    st.session_state.setdefault("last_symptoms", "")
    st.session_state.setdefault("config_sig", "")
    st.session_state.setdefault("agent_working", None)
    st.session_state.setdefault("sidebar_message", None)


def _config_signature(plan_id: str, tipo: str, poliza: str) -> str:
    return f"{plan_id}|{tipo}|{poliza}"


def _reset_chat(paciente: str, plan_nombre: str, poliza: str) -> None:
    st.session_state.messages = [
        {"role": "assistant", "content": build_greeting(paciente, plan_nombre, poliza)}
    ]
    st.session_state.last_response = None
    st.session_state.last_symptoms = ""
    st.session_state.agent_context = None
    st.session_state.agent_working = None
    st.session_state.sidebar_message = None
    st.session_state.agent = CopayAgent()


def _run_agent(text: str, plan_id: str, tipo: str, paciente: str, poliza: str):
    agent: CopayAgent = st.session_state.agent
    response = agent.process_message(
        text,
        plan_id,
        tipo,
        paciente=paciente,
        poliza=poliza,
        context=st.session_state.agent_context,
    )
    if response.agent_context:
        st.session_state.agent_context = response.agent_context
        agent._last_context = response.agent_context
    return response


def _is_symptom_message(text: str) -> bool:
    t = text.lower()
    if t.startswith("¿") or "comparar" in t or "documento" in t:
        return False
    if "emergencia" in t and any(w in t for w in ("cuánto", "cuanto", "pagar", "pagaria", "pagaría")):
        return False
    return True


def _assistant_body(user_text: str, response) -> str:
    if response.copay_result and _is_symptom_message(user_text):
        return build_structured_reply(response)
    return response.chat_text


def _enqueue_user(text: str) -> None:
    text = text.strip()
    if not text:
        return
    st.session_state.messages.append({"role": "user", "content": text})
    st.session_state.agent_working = text


def _complete_agent_turn(
    user_text: str,
    plan_id: str,
    tipo: str,
    paciente: str,
    poliza: str,
) -> None:
    response = _run_agent(user_text, plan_id, tipo, paciente, poliza)
    body = _assistant_body(user_text, response)
    st.session_state.messages.append({"role": "assistant", "content": body})
    st.session_state.last_response = response
    if response.copay_result and _is_symptom_message(user_text):
        st.session_state.last_symptoms = user_text


def _maybe_recalc(plan_id: str, tipo: str, paciente: str, poliza: str) -> None:
    sig = _config_signature(plan_id, tipo, poliza)
    if not st.session_state.last_symptoms:
        st.session_state.config_sig = sig
        return
    if sig == st.session_state.config_sig:
        return

    st.session_state.config_sig = sig
    response = _run_agent(
        st.session_state.last_symptoms, plan_id, tipo, paciente, poliza
    )
    tipo_label = "Ambulatorio" if tipo == "ambulatorio" else "Emergencia"
    note = f"_Actualizado según tu póliza · **{PLAN_LABELS[plan_id]}** · {tipo_label}_"
    body = _assistant_body(st.session_state.last_symptoms, response)
    st.session_state.messages.append(
        {"role": "assistant", "content": f"{note}\n\n{body}"}
    )
    st.session_state.last_response = response


def _render_chat_history() -> None:
    for msg in st.session_state.messages:
        avatar = "🤖" if msg["role"] == "assistant" else "👤"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])


def _render_chat_input(plan_id: str, tipo: str, paciente: str, poliza: str) -> None:
    resp = st.session_state.last_response
    if resp and resp.follow_ups and not st.session_state.agent_working:
        st.caption("También puedes preguntar:")
        cols = st.columns(2)
        for i, question in enumerate(resp.follow_ups[:4]):
            with cols[i % 2]:
                if st.button(question, key=f"fu_{i}", use_container_width=True):
                    _enqueue_user(question)
                    st.rerun(scope="fragment")

    if st.session_state.agent_working:
        user_text = st.session_state.agent_working
        with st.chat_message("assistant", avatar="🤖"):
            placeholder = st.empty()
            placeholder.markdown("_Un momento, estoy revisando tu consulta..._")
            _complete_agent_turn(user_text, plan_id, tipo, paciente, poliza)
            placeholder.markdown(st.session_state.messages[-1]["content"])
        st.session_state.agent_working = None
        st.rerun(scope="fragment")
        return

    if user_input := st.chat_input("Describe tus síntomas o haz una pregunta..."):
        _enqueue_user(user_input)
        st.rerun(scope="fragment")


def _render_results(plan_id: str, paciente: str, poliza: str, engine: CopayEngine) -> None:
    resp = st.session_state.last_response
    if not resp or not resp.copay_result:
        st.info("Cuéntame cómo te sientes en el chat para calcular tu copago y recomendarte un centro en red.")
        return

    r = resp.copay_result
    top = resp.hospitals[0] if resp.hospitals else None

    st.success(
        f"**{r.especialidad_nombre}** · Copago **${r.copago:.2f}** · "
        f"**{top.nombre if top else '—'}**"
    )

    t1, t2, t3 = st.tabs(["Resumen", "Red hospitalaria", "Detalle"])

    with t1:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Copago", f"${r.copago:.2f}")
        c2.metric("Cobertura", f"{r.cobertura_porcentaje}%")
        c3.metric("Deducible rest.", f"${r.deducible_restante:.0f}")
        c4.metric("Consulta ref.", f"${r.costo_consulta_estimado:.0f}")
        render_copay_split_chart(r)
        render_plan_comparison_table(resp.plan_comparison, plan_id)

    with t2:
        if resp.hospitals:
            df = pd.DataFrame(
                [{"Hospital": h.nombre, "USD": h.costo_total} for h in resp.hospitals[:5]]
            ).set_index("Hospital")
            st.bar_chart(df["USD"], color="#0d9488")
            render_hospital_map(engine, resp.specialty_id or "medicina_general", r.copago)
            for i, h in enumerate(resp.hospitals[:3]):
                badge = " 🏆" if i == 0 else ""
                st.markdown(
                    f"**{h.ranking}. {h.nombre}**{badge} — {h.ciudad} — **${h.costo_total:.2f}**"
                )

    with t3:
        render_agent_timeline(resp.agent_steps)
        if resp.guide:
            st.markdown("**Documentos para tu cita:** " + ", ".join(resp.guide.documentos))
        report = build_report(resp, paciente, poliza, st.session_state.last_symptoms)
        st.download_button(
            "📥 Descargar estimación",
            report,
            "estimacion_saludia.md",
            "text/markdown",
            use_container_width=True,
        )


@st.fragment
def _conversation_panel(
    plan_id: str,
    tipo: str,
    paciente: str,
    poliza: str,
    engine: CopayEngine,
) -> None:
    if st.session_state.sidebar_message:
        _enqueue_user(st.session_state.sidebar_message)
        st.session_state.sidebar_message = None
        st.rerun(scope="fragment")

    _maybe_recalc(plan_id, tipo, paciente, poliza)

    col_chat, col_results = st.columns([1.5, 1], gap="large")
    with col_chat:
        st.subheader("💬 Asistente SaludIA")
        _render_chat_history()
        _render_chat_input(plan_id, tipo, paciente, poliza)
    with col_results:
        st.subheader("📊 Tu estimación")
        _render_results(plan_id, paciente, poliza, engine)


def main() -> None:
    _init()
    engine = CopayEngine()

    st.markdown(
        """
        <div class="hero-banner">
            <h1>🏥 SaludIA</h1>
            <p>Conoce tu copago antes de atenderse · Especialidad · Cobertura · Red hospitalaria</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.header("Mi seguro")

        policies = engine.list_policies()
        poliza = st.selectbox(
            "Número de póliza",
            list(policies.keys()),
            format_func=lambda p: f"{p} — {policies[p]}",
        )
        pdata = engine.get_policy(poliza) or {}
        paciente = pdata.get("titular", "Paciente")
        plan_id = pdata.get("plan_id", "plan_oro")
        vigencia = pdata.get("vigencia", "")

        st.markdown(f"**Titular:** {paciente}")
        st.markdown(f"**Plan contratado:** {PLAN_LABELS.get(plan_id, plan_id)}")
        if vigencia:
            st.caption(f"Vigencia hasta {vigencia}")

        tipo = st.radio(
            "Tipo de visita",
            ["ambulatorio", "emergencia"],
            format_func=lambda x: "Ambulatorio" if x == "ambulatorio" else "Emergencia",
        )

        llm_status = get_llm().describe_mode()
        st.caption(f"🟢 {llm_status}" if get_llm().is_available() else f"⚪ {llm_status}")

        st.divider()
        st.markdown("**Consultas frecuentes**")
        for label, example in [
            ("🦴 Dolor de rodilla", "Me duele la rodilla al caminar"),
            ("❤️ Presión en el pecho", "Siento presión en el pecho"),
            ("🤒 Fiebre y tos", "Tengo fiebre y tos"),
        ]:
            if st.button(label, use_container_width=True, key=f"ex_{label}"):
                st.session_state.sidebar_message = example
                st.rerun()

        if st.button("🔄 Nueva consulta", type="primary", use_container_width=True):
            _reset_chat(paciente, PLAN_LABELS[plan_id], poliza)
            st.session_state.config_sig = _config_signature(plan_id, tipo, poliza)
            st.rerun()

    if not st.session_state.messages:
        _reset_chat(paciente, PLAN_LABELS[plan_id], poliza)
        st.session_state.config_sig = _config_signature(plan_id, tipo, poliza)

    _conversation_panel(plan_id, tipo, paciente, poliza, engine)


if __name__ == "__main__":
    main()
