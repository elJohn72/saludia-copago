# hackIAthon Copago Agent Constitution

## Core Principles

### I. Spec-Driven Development

Toda funcionalidad debe existir primero en `specs/` antes de implementarse en `src/`.
El código es la expresión ejecutable de la especificación, no la fuente de verdad.

### II. Precisión Financiera (NON-NEGOTIABLE)

Los montos de copago, cobertura y deducible se calculan exclusivamente con `CopayEngine`
(reglas determinísticas sobre JSON). El LLM extrae síntomas y redacta respuestas;
nunca inventa cifras.

### III. Simplicidad y MVP

Sin base de datos, autenticación ni integraciones externas en v1.
Datos mock en JSON. Stack mínimo: Python 3.11+, Streamlit, Groq API (opcional).

### IV. Calidad Verificable

Tests unitarios obligatorios para `CopayEngine`. `quickstart.md` define el checklist
de demo para evaluadores. Fallback funcional sin API key (keywords).

### V. UX de Confianza en Salud

Interfaz en español, tono profesional y cercano. Demo completable en menos de 2 minutos.
Layout wide: sidebar + chat + panel de resultados.

## Restricciones Técnicas

- Deploy: Streamlit Community Cloud con auto-deploy desde GitHub
- Secretos (`GROQ_API_KEY`) solo en variables de entorno / Streamlit Secrets
- Sin credenciales en el repositorio

## Governance

- Cambios de alcance requieren actualizar `spec.md` antes de modificar código
- Violaciones a principios II o III deben justificarse en `plan.md` → Complexity Tracking
- Entregables hackIAthon: URL pública del agente + repo GitHub

**Version**: 1.0.0 | **Ratified**: 2026-05-18 | **Last Amended**: 2026-05-18
