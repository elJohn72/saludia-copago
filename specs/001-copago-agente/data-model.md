# Data Model: Estimador de Copago

## InsurancePlan

| Field | Type | Description |
|-------|------|-------------|
| id | string | plan_basico, plan_plus, plan_oro |
| nombre | string | Nombre display |
| copago_ambulatorio | float | USD |
| copago_emergencia | float | USD |
| copago_hospitalizacion | float | USD |
| cobertura_porcentaje | int | 0-100 |
| deducible_anual | float | USD |
| deducible_consumido | float | USD ya usado |

## Hospital

| Field | Type | Description |
|-------|------|-------------|
| id | string | Identificador único |
| nombre | string | Nombre del hospital |
| ciudad | string | Ciudad |
| factor_tarifa | float | Multiplicador de costo (1.0 = base) |
| especialidades | string[] | IDs de especialidades disponibles |

## Specialty

| Field | Type | Description |
|-------|------|-------------|
| id | string | cardiologia, traumatologia, etc. |
| nombre | string | Nombre display |
| keywords | string[] | Palabras para detección fallback |

## ConsultationRequest

| Field | Type | Description |
|-------|------|-------------|
| sintomas | string | Texto del paciente |
| plan_id | string | ID del plan seleccionado |
| tipo_servicio | enum | ambulatorio \| emergencia |

## CopayResult

| Field | Type | Description |
|-------|------|-------------|
| especialidad_id | string | |
| especialidad_nombre | string | |
| copago | float | USD |
| cobertura_porcentaje | int | |
| deducible_restante | float | deducible_anual - deducible_consumido |
| tipo_servicio | string | |

## HospitalRecommendation

| Field | Type | Description |
|-------|------|-------------|
| hospital_id | string | |
| nombre | string | |
| ciudad | string | |
| costo_total | float | copago × factor_tarifa |
| ranking | int | 1 = más económico |

## SessionState

| Field | Type | Description |
|-------|------|-------------|
| messages | list | Historial chat [{role, content}] |
| last_result | CopayResult \| null | Último cálculo |
| last_hospitals | list | Últimas recomendaciones |

## Relaciones

- ConsultationRequest → CopayResult (via CopayEngine.calcular)
- CopayResult + Hospital[] → HospitalRecommendation[] (via CopayEngine.recomendar)
