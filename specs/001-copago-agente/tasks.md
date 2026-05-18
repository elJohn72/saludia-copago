# Tasks: Estimador de Copago

**Input**: specs/001-copago-agente/
**Prerequisites**: plan.md, spec.md, data-model.md, contracts/

## Phase 1: Setup

- [x] T001 Crear estructura src/, tests/unit/
- [x] T002 requirements.txt, .env.example, .gitignore
- [x] T003 [P] JSON mock en src/data/

## Phase 2: Foundational

- [x] T004 CopayEngine en src/domain/copay_engine.py
- [x] T005 [P] Tests tests/unit/test_copay_engine.py
- [x] T006 prompts.py + detect_specialty_keywords

## Phase 3: US1+US2 MVP

- [x] T007 orchestrator.py — LLM + fallback + rules
- [x] T008 streamlit_app.py — chat + panel resultados
- [x] T009 Sidebar plan/tipo/ejemplos/reiniciar

## Phase 4: Polish

- [x] T010 README.md con links y quickstart
- [ ] T011 Deploy Streamlit Cloud (manual post-push)
- [ ] T012 Email entrega hackIAthon (manual)

## Dependencies

Setup → Foundational → US1+US2 → Polish

## MVP Checkpoint

US1 + US2 completos cuando quickstart checklist pasa localmente.
