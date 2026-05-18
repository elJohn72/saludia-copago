# Research: Estimador de Copago

## Decisiones técnicas

| Área | Decisión | Rationale |
|------|----------|-----------|
| UI | Streamlit 1.33+ | Chat nativo, deploy gratis, ideal MBP |
| Deploy | Streamlit Cloud | Auto-deploy GitHub, sin Docker |
| LLM | Groq llama-3.3-70b-versatile | Free tier, rápido |
| Fallback | Keywords en specialties.json | App funcional sin API key |
| Datos | JSON estático | Suficiente para demo hackIAthon |
| Cálculo | Python puro | Auditabilidad, tests unitarios |

## Alternativas descartadas

- **Vercel**: no ejecuta Streamlit (WebSockets + proceso persistente)
- **Render**: válido pero más config; Streamlit Cloud es más directo
- **Notion API**: fuera de alcance v1, añade complejidad
- **LLM para montos**: viola constitution, riesgo alucinaciones

## Groq API

- Modelo: `llama-3.3-70b-versatile`
- Uso: extracción JSON de especialidad + redacción final
- Env var: `GROQ_API_KEY`

## Streamlit Cloud

- Main file: `streamlit_app.py`
- Secrets TOML: `GROQ_API_KEY = "gsk_..."`
- Push a `main` → redeploy automático
