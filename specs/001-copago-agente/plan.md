# Implementation Plan: Estimador de Copago

**Branch**: `001-copago-agente` | **Date**: 2026-05-18 | **Spec**: [spec.md](./spec.md)

## Summary

Agente conversacional Streamlit que recibe síntomas del paciente, identifica especialidad
(vía Groq o keywords), calcula copago con reglas determinísticas y recomienda hospital
en red. Deploy en Streamlit Cloud con auto-deploy desde GitHub.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: streamlit>=1.33, groq>=0.4, python-dotenv, pydantic>=2.0
**Storage**: JSON estático en `src/data/`
**Testing**: pytest
**Target Platform**: Streamlit Community Cloud + MacBook local
**Project Type**: single-project web app
**Performance Goals**: respuesta < 5s con LLM, < 1s en fallback
**Constraints**: gratis, sin DB, copagos determinísticos
**Scale/Scope**: demo hackIAthon, 3 planes, 6 hospitales

## Constitution Check

- [x] Copagos calculados por CopayEngine, no LLM
- [x] Stack mínimo sin over-engineering
- [x] Tests unitarios del motor
- [x] Español en UI
- [x] Sin secretos en repo

## Project Structure

### Documentation

```text
specs/001-copago-agente/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── agent-interface.md
└── tasks.md
```

### Source Code

```text
src/
├── agent/
│   ├── orchestrator.py
│   └── prompts.py
├── domain/
│   └── copay_engine.py
└── data/
    ├── insurance_plans.json
    ├── hospitals.json
    └── specialties.json
tests/unit/
└── test_copay_engine.py
streamlit_app.py
requirements.txt
.env.example
.gitignore
README.md
```

**Structure Decision**: Single project. `streamlit_app.py` en raíz para Streamlit Cloud.

## Architecture

```
streamlit_app.py → CopayAgent (orchestrator) → Groq API (optional)
                                              → CopayEngine → JSON data
```

## Complexity Tracking

Sin violaciones a la constitution.
