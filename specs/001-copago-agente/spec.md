# Feature Specification: Estimador de Copago y Cobertura

**Feature Branch**: `001-copago-agente`
**Created**: 2026-05-18
**Status**: Approved
**Input**: Reto 3 hackIAthon — agente conversacional para pacientes asegurados

## User Scenarios & Testing

### User Story 1 - Estimar copago por síntoma (Priority: P1)

Como paciente asegurado, describo mis síntomas en lenguaje natural y recibo
el copago estimado según mi plan y tipo de visita.

**Why this priority**: Es el núcleo del reto hackIAthon.

**Independent Test**: Seleccionar Plan Oro + Ambulatorio, escribir "me duele la rodilla",
verificar copago $25 y especialidad Traumatología.

**Acceptance Scenarios**:

1. **Given** plan Oro y tipo ambulatorio, **When** el usuario describe dolor de rodilla,
   **Then** el sistema muestra copago $25, cobertura 90% y deducible restante $120.
2. **Given** plan Básico y tipo emergencia, **When** el usuario describe dolor de pecho,
   **Then** el copago es mayor que en ambulatorio ($80 vs $40).

---

### User Story 2 - Recomendar hospital en red (Priority: P1)

Como paciente, quiero saber qué hospital de la red me conviene más económicamente.

**Why this priority**: Requisito explícito del reto (hospital más económico en la red).

**Independent Test**: Tras consulta de traumatología, Hospital Metropolitano aparece
primero con menor costo total.

**Acceptance Scenarios**:

1. **Given** especialidad traumatología calculada, **When** hay hospitales en red,
   **Then** se muestra el más económico destacado y alternativas en lista.
2. **Given** ningún hospital con la especialidad, **When** se calcula copago,
   **Then** se informa al usuario y se sugieren opciones de medicina general.

---

### User Story 3 - Configurar plan y tipo de visita (Priority: P2)

Como paciente, selecciono mi plan y tipo de atención antes o durante la consulta.

**Acceptance Scenarios**:

1. **Given** sidebar visible, **When** cambio de Plan Plus a Plan Oro,
   **Then** el siguiente cálculo usa las reglas del Plan Oro.
2. **Given** tipo ambulatorio, **When** cambio a emergencia,
   **Then** el copago recalculado es el de emergencia.

---

### User Story 4 - Demo rápida para evaluadores (Priority: P2)

Como evaluador del hackIAthon, uso ejemplos precargados para probar el agente en segundos.

**Acceptance Scenarios**:

1. **Given** app cargada, **When** clic en ejemplo "Me duele la rodilla al caminar",
   **Then** se dispara el flujo completo sin escribir manualmente.

---

### Edge Cases

- Síntoma ambiguo → medicina general + mensaje de aclaración
- Sin GROQ_API_KEY → detección por keywords, app funcional
- LLM timeout/error → fallback keywords + cálculo por reglas
- Nueva consulta → estado de chat y panel reseteados

## Requirements

### Functional Requirements

- **FR-001**: Chat conversacional en español con historial
- **FR-002**: Selector de plan (Básico, Plus, Oro) en sidebar
- **FR-003**: Selector tipo visita (ambulatorio / emergencia)
- **FR-004**: Motor de copago determinístico desde JSON
- **FR-005**: Ranking de hospitales por costo total (copago × factor tarifa)
- **FR-006**: Panel de métricas: especialidad, copago, cobertura, deducible, hospital
- **FR-007**: Botón "Nueva consulta" que resetea estado
- **FR-008**: Tres ejemplos precargados en sidebar
- **FR-009**: LLM (Groq) para extracción de especialidad y redacción; no para montos

### Key Entities

- **InsurancePlan**: plan de seguro con copagos y cobertura
- **Hospital**: hospital en red con especialidades y factor de tarifa
- **Specialty**: especialidad médica con keywords de detección
- **CopayResult**: resultado de cálculo de copago
- **HospitalRecommendation**: hospital rankeado por costo

## Success Criteria

- **SC-001**: Evaluador completa demo en < 2 minutos
- **SC-002**: Mismos inputs producen mismos montos (determinístico)
- **SC-003**: App desplegada en URL pública Streamlit Cloud
- **SC-004**: Repo GitHub público con specs y README

## Assumptions

- Datos de planes y hospitales son mock (demo hackIAthon)
- Paciente no requiere login
- Moneda USD para la demo
- Una sola sesión por usuario en Streamlit (session_state)
