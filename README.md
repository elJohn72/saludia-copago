# SaludIA — Estimador de Copago y Cobertura

Asistente conversacional para pacientes asegurados. Describe tus síntomas y SaludIA te indica la especialidad recomendada, tu **copago exacto** y el **centro en red** más conveniente.

## Inicio rápido

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # configura GROQ_API_KEY (opcional)
pytest tests/unit/ -v
streamlit run streamlit_app.py
```

Abre **http://localhost:8501**, selecciona tu póliza e inicia la conversación.

## Funcionalidades

- Identificación automática de plan según póliza
- Clasificación de síntomas y nivel de urgencia
- Cálculo determinístico de copago (Básico, Plus, Oro)
- Ranking de hospitales en red por costo
- Comparativa de planes y tipos de visita
- Descarga de estimación en Markdown

## Arquitectura

```
streamlit_app.py → CopayAgent → LLM (interpretación y redacción)
                              → CopayEngine (cálculo de montos)
                              → Datos de planes, pólizas y red hospitalaria
```

Los montos **siempre** los calcula el motor de reglas; el modelo de lenguaje interpreta síntomas y redacta respuestas.

## Deploy (Streamlit Cloud)

1. Sube el repositorio a GitHub
2. Conecta en [share.streamlit.io](https://share.streamlit.io)
3. Archivo principal: `streamlit_app.py`
4. Secrets:

```toml
GROQ_API_KEY = "gsk_..."
LLM_PROVIDER = "groq"
LLM_MODEL = "llama-3.3-70b-versatile"
```

## Documentación técnica

- [Especificación](specs/001-copago-agente/spec.md)
- [Plan de implementación](specs/001-copago-agente/plan.md)
