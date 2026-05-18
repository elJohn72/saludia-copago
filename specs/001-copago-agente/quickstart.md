# Quickstart: Demo Evaluador hackIAthon

## Prerrequisitos

- Python 3.11+
- Opcional: `GROQ_API_KEY` en `.env`

## Local

```bash
cd hackIAthon
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # agregar GROQ_API_KEY si tienes
pytest tests/unit/ -v
streamlit run streamlit_app.py
```

## Checklist demo (2 minutos)

- [ ] 1. Abrir app (local o Streamlit Cloud)
- [ ] 2. Sidebar: seleccionar **Plan Oro** + **Ambulatorio**
- [ ] 3. Clic ejemplo **"Me duele la rodilla al caminar"**
- [ ] 4. Verificar chat: menciona **Traumatología**
- [ ] 5. Panel derecho: copago **$25**, cobertura **90%**
- [ ] 6. Hospital recomendado: **Hospital Metropolitano** (primero)
- [ ] 7. Cambiar a **Emergencia** → nuevo mensaje → copago **$50**
- [ ] 8. Clic **Nueva consulta** → chat y panel limpios

## Casos de prueba adicionales

| Input | Plan | Tipo | Esperado |
|-------|------|------|----------|
| dolor de pecho | Oro | Ambulatorio | Cardiología, $25 |
| dolor de cabeza | Básico | Ambulatorio | Neurología, $40 |
| fiebre y tos | Plus | Ambulatorio | Medicina General, $30 |

## Deploy Streamlit Cloud

1. Push repo a GitHub
2. share.streamlit.io → New app → repo → `streamlit_app.py`
3. Secrets: `GROQ_API_KEY`
4. URL pública lista para entregar a hackiathon@viamatica.com
